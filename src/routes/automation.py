from flask import Blueprint, request, jsonify, render_template_string
from datetime import datetime
import logging
import os
import sys

# Add the src directory to the path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.models.email_automation import db, PendingEmail, EmailMonitor, CharacterProfile, EmailLog
from src.services.gmail_service import GmailService
from src.services.character_service import CharacterService

automation_bp = Blueprint('automation', __name__)
logger = logging.getLogger(__name__)

# Initialize services
gmail_service = GmailService()
character_service = CharacterService()

@automation_bp.route('/check-emails', methods=['POST'])
def check_emails():
    """Check for new emails and generate responses"""
    try:
        # Get monitoring configuration
        monitor = EmailMonitor.query.filter_by(is_active=True).first()
        if not monitor:
            return jsonify({'error': 'No active email monitoring configuration found'}), 400
        
        # Check for new emails
        subject_keywords = monitor.get_subject_keywords()
        content_keywords = monitor.get_content_keywords()
        
        new_emails = gmail_service.check_for_new_emails(
            subject_keywords=subject_keywords,
            content_keywords=content_keywords,
            sender_email=monitor.stepmom_email
        )
        
        processed_emails = []
        
        for email in new_emails:
            # Check if we've already processed this email
            existing = PendingEmail.query.filter_by(original_email_id=email['id']).first()
            if existing:
                continue
            
            # Select responding character
            responding_character = character_service.select_responding_character(
                email['body'], 
                context=""
            )
            
            # Generate response
            response = character_service.generate_response(
                responding_character, 
                email, 
                context=""
            )
            
            # Create pending email record
            pending_email = PendingEmail(
                original_email_id=email['id'],
                original_subject=email['subject'],
                original_content=email['body'],
                original_sender=email['sender'],
                responding_character=responding_character,
                generated_subject=response['subject'],
                generated_content=response['body']
            )
            
            db.session.add(pending_email)
            
            # Log the activity
            log_entry = EmailLog(
                email_id=email['id'],
                action='generated',
                character=responding_character,
                details=f"Generated response for email from {email['sender']}"
            )
            db.session.add(log_entry)
            
            processed_emails.append({
                'email_id': email['id'],
                'character': responding_character,
                'subject': response['subject']
            })
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'processed_count': len(processed_emails),
            'emails': processed_emails
        })
        
    except Exception as e:
        logger.error(f"Error checking emails: {str(e)}")
        return jsonify({'error': str(e)}), 500

@automation_bp.route('/pending-emails', methods=['GET'])
def get_pending_emails():
    """Get all pending emails for review"""
    try:
        pending_emails = PendingEmail.query.filter_by(status='pending').order_by(PendingEmail.created_at.desc()).all()
        
        emails_data = [email.to_dict() for email in pending_emails]
        
        return jsonify({
            'success': True,
            'pending_emails': emails_data
        })
        
    except Exception as e:
        logger.error(f"Error getting pending emails: {str(e)}")
        return jsonify({'error': str(e)}), 500

@automation_bp.route('/approve-email/<int:email_id>', methods=['POST'])
def approve_email(email_id):
    """Approve and send an email"""
    try:
        data = request.get_json()
        
        pending_email = PendingEmail.query.get(email_id)
        if not pending_email:
            return jsonify({'error': 'Email not found'}), 404
        
        # Get any modifications from the request
        final_subject = data.get('subject', pending_email.generated_subject)
        final_content = data.get('content', pending_email.generated_content)
        admin_notes = data.get('notes', '')
        
        # Update the pending email
        pending_email.generated_subject = final_subject
        pending_email.generated_content = final_content
        pending_email.admin_notes = admin_notes
        pending_email.status = 'approved'
        pending_email.reviewed_at = datetime.utcnow()
        
        # Send the email
        sent_message_id = gmail_service.send_email(
            to_email=pending_email.original_sender,
            subject=final_subject,
            body=final_content,
            reply_to_message_id=pending_email.original_email_id
        )
        
        if sent_message_id:
            pending_email.status = 'sent'
            pending_email.sent_at = datetime.utcnow()
            
            # Mark original email as read
            gmail_service.mark_as_read(pending_email.original_email_id)
            
            # Log the activity
            log_entry = EmailLog(
                email_id=pending_email.original_email_id,
                action='sent',
                character=pending_email.responding_character,
                details=f"Email sent successfully. Message ID: {sent_message_id}"
            )
            db.session.add(log_entry)
            
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Email approved and sent successfully',
                'sent_message_id': sent_message_id
            })
        else:
            pending_email.status = 'failed'
            db.session.commit()
            return jsonify({'error': 'Failed to send email'}), 500
        
    except Exception as e:
        logger.error(f"Error approving email: {str(e)}")
        return jsonify({'error': str(e)}), 500

@automation_bp.route('/reject-email/<int:email_id>', methods=['POST'])
def reject_email(email_id):
    """Reject an email"""
    try:
        data = request.get_json()
        
        pending_email = PendingEmail.query.get(email_id)
        if not pending_email:
            return jsonify({'error': 'Email not found'}), 404
        
        pending_email.status = 'rejected'
        pending_email.admin_notes = data.get('notes', '')
        pending_email.reviewed_at = datetime.utcnow()
        
        # Log the activity
        log_entry = EmailLog(
            email_id=pending_email.original_email_id,
            action='rejected',
            character=pending_email.responding_character,
            details=f"Email rejected: {data.get('notes', 'No reason provided')}"
        )
        db.session.add(log_entry)
        
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': 'Email rejected successfully'
        })
        
    except Exception as e:
        logger.error(f"Error rejecting email: {str(e)}")
        return jsonify({'error': str(e)}), 500

@automation_bp.route('/configure', methods=['GET', 'POST'])
def configure_monitoring():
    """Configure email monitoring settings"""
    if request.method == 'GET':
        monitor = EmailMonitor.query.filter_by(is_active=True).first()
        if monitor:
            return jsonify({
                'success': True,
                'configuration': {
                    'subject_keywords': monitor.get_subject_keywords(),
                    'content_keywords': monitor.get_content_keywords(),
                    'stepmom_email': monitor.stepmom_email,
                    'is_active': monitor.is_active
                }
            })
        else:
            return jsonify({
                'success': True,
                'configuration': {
                    'subject_keywords': [],
                    'content_keywords': [],
                    'stepmom_email': '',
                    'is_active': False
                }
            })
    
    elif request.method == 'POST':
        try:
            data = request.get_json()
            
            # Deactivate existing monitors
            EmailMonitor.query.update({'is_active': False})
            
            # Create new monitor
            monitor = EmailMonitor(
                stepmom_email=data['stepmom_email'],
                is_active=True
            )
            monitor.set_subject_keywords(data['subject_keywords'])
            monitor.set_content_keywords(data['content_keywords'])
            
            db.session.add(monitor)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': 'Configuration updated successfully'
            })
            
        except Exception as e:
            logger.error(f"Error configuring monitoring: {str(e)}")
            return jsonify({'error': str(e)}), 500

@automation_bp.route('/characters', methods=['GET'])
def get_characters():
    """Get all character information"""
    try:
        characters = character_service.get_all_characters()
        character_info = {}
        
        for char_name in characters:
            character_info[char_name] = character_service.get_character_info(char_name)
        
        return jsonify({
            'success': True,
            'characters': character_info
        })
        
    except Exception as e:
        logger.error(f"Error getting characters: {str(e)}")
        return jsonify({'error': str(e)}), 500

@automation_bp.route('/logs', methods=['GET'])
def get_logs():
    """Get email activity logs"""
    try:
        limit = request.args.get('limit', 50, type=int)
        logs = EmailLog.query.order_by(EmailLog.timestamp.desc()).limit(limit).all()
        
        logs_data = []
        for log in logs:
            logs_data.append({
                'id': log.id,
                'email_id': log.email_id,
                'action': log.action,
                'character': log.character,
                'details': log.details,
                'timestamp': log.timestamp.isoformat()
            })
        
        return jsonify({
            'success': True,
            'logs': logs_data
        })
        
    except Exception as e:
        logger.error(f"Error getting logs: {str(e)}")
        return jsonify({'error': str(e)}), 500

@automation_bp.route('/dashboard')
def dashboard():
    """Serve the main dashboard HTML"""
    html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gmail Automation Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; }
        .card { background: white; padding: 20px; margin: 20px 0; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        .header { text-align: center; color: #333; }
        .button { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; margin: 5px; }
        .button:hover { background: #0056b3; }
        .button.approve { background: #28a745; }
        .button.reject { background: #dc3545; }
        .pending-email { border-left: 4px solid #ffc107; margin: 10px 0; padding: 15px; background: #fff3cd; }
        .character-tag { display: inline-block; padding: 4px 8px; border-radius: 12px; font-size: 12px; font-weight: bold; }
        .gracie { background: #ffb3ba; color: #721c24; }
        .willa { background: #bae1ff; color: #0c5460; }
        .cash { background: #baffc9; color: #155724; }
        .zane { background: #ffffba; color: #856404; }
        .status { padding: 20px; text-align: center; }
        textarea { width: 100%; min-height: 100px; margin: 10px 0; }
        input[type="text"], input[type="email"] { width: 100%; padding: 8px; margin: 5px 0; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📧 Gmail Automation Dashboard</h1>
            <p>Managing email responses for Gracie, Willa, Cash, and Zane</p>
        </div>
        
        <div class="card">
            <h2>Quick Actions</h2>
            <button class="button" onclick="checkEmails()">Check for New Emails</button>
            <button class="button" onclick="loadPendingEmails()">Refresh Pending Emails</button>
            <button class="button" onclick="showConfiguration()">Configure Settings</button>
        </div>
        
        <div class="card">
            <h2>Pending Emails for Review</h2>
            <div id="pendingEmails">
                <div class="status">Click "Refresh Pending Emails" to load pending emails...</div>
            </div>
        </div>
        
        <div class="card" id="configCard" style="display: none;">
            <h2>Configuration</h2>
            <div>
                <label>Stepmom's Email:</label>
                <input type="email" id="stepmomEmail" placeholder="stepmom@example.com">
            </div>
            <div>
                <label>Subject Keywords (comma-separated):</label>
                <input type="text" id="subjectKeywords" placeholder="kids, family, love">
            </div>
            <div>
                <label>Content Keywords (comma-separated):</label>
                <input type="text" id="contentKeywords" placeholder="miss you, love, how are you">
            </div>
            <button class="button" onclick="saveConfiguration()">Save Configuration</button>
        </div>
    </div>

    <script>
        function checkEmails() {
            fetch('/api/automation/check-emails', { method: 'POST' })
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        alert(`Found ${data.processed_count} new emails to process!`);
                        loadPendingEmails();
                    } else {
                        alert('Error: ' + data.error);
                    }
                })
                .catch(error => alert('Error: ' + error));
        }
        
        function loadPendingEmails() {
            fetch('/api/automation/pending-emails')
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        displayPendingEmails(data.pending_emails);
                    } else {
                        alert('Error: ' + data.error);
                    }
                })
                .catch(error => alert('Error: ' + error));
        }
        
        function displayPendingEmails(emails) {
            const container = document.getElementById('pendingEmails');
            if (emails.length === 0) {
                container.innerHTML = '<div class="status">No pending emails found.</div>';
                return;
            }
            
            container.innerHTML = emails.map(email => `
                <div class="pending-email">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <h3>From: ${email.original_sender}</h3>
                        <span class="character-tag ${email.responding_character.toLowerCase()}">${email.responding_character}</span>
                    </div>
                    <p><strong>Original Subject:</strong> ${email.original_subject}</p>
                    <p><strong>Original Content:</strong></p>
                    <div style="background: #f8f9fa; padding: 10px; border-radius: 4px; margin: 10px 0;">
                        ${email.original_content.substring(0, 200)}${email.original_content.length > 200 ? '...' : ''}
                    </div>
                    
                    <p><strong>Generated Response:</strong></p>
                    <input type="text" id="subject_${email.id}" value="${email.generated_subject}" placeholder="Subject">
                    <textarea id="content_${email.id}" placeholder="Email content">${email.generated_content}</textarea>
                    <textarea id="notes_${email.id}" placeholder="Admin notes (optional)"></textarea>
                    
                    <div>
                        <button class="button approve" onclick="approveEmail(${email.id})">✓ Approve & Send</button>
                        <button class="button reject" onclick="rejectEmail(${email.id})">✗ Reject</button>
                    </div>
                </div>
            `).join('');
        }
        
        function approveEmail(emailId) {
            const subject = document.getElementById(`subject_${emailId}`).value;
            const content = document.getElementById(`content_${emailId}`).value;
            const notes = document.getElementById(`notes_${emailId}`).value;
            
            fetch(`/api/automation/approve-email/${emailId}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ subject, content, notes })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    alert('Email approved and sent successfully!');
                    loadPendingEmails();
                } else {
                    alert('Error: ' + data.error);
                }
            })
            .catch(error => alert('Error: ' + error));
        }
        
        function rejectEmail(emailId) {
            const notes = document.getElementById(`notes_${emailId}`).value;
            
            fetch(`/api/automation/reject-email/${emailId}`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ notes })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    alert('Email rejected successfully!');
                    loadPendingEmails();
                } else {
                    alert('Error: ' + data.error);
                }
            })
            .catch(error => alert('Error: ' + error));
        }
        
        function showConfiguration() {
            const configCard = document.getElementById('configCard');
            configCard.style.display = configCard.style.display === 'none' ? 'block' : 'none';
            
            // Load current configuration
            fetch('/api/automation/configure')
                .then(response => response.json())
                .then(data => {
                    if (data.success) {
                        const config = data.configuration;
                        document.getElementById('stepmomEmail').value = config.stepmom_email || '';
                        document.getElementById('subjectKeywords').value = config.subject_keywords.join(', ');
                        document.getElementById('contentKeywords').value = config.content_keywords.join(', ');
                    }
                });
        }
        
        function saveConfiguration() {
            const stepmomEmail = document.getElementById('stepmomEmail').value;
            const subjectKeywords = document.getElementById('subjectKeywords').value.split(',').map(k => k.trim()).filter(k => k);
            const contentKeywords = document.getElementById('contentKeywords').value.split(',').map(k => k.trim()).filter(k => k);
            
            fetch('/api/automation/configure', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    stepmom_email: stepmomEmail,
                    subject_keywords: subjectKeywords,
                    content_keywords: contentKeywords
                })
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    alert('Configuration saved successfully!');
                    document.getElementById('configCard').style.display = 'none';
                } else {
                    alert('Error: ' + data.error);
                }
            })
            .catch(error => alert('Error: ' + error));
        }
        
        // Load pending emails on page load
        loadPendingEmails();
    </script>
</body>
</html>
    """
    return html_template

