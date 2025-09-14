import os
import base64
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from googleapiclient.discovery import build
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
import logging

# Gmail API scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly', 
          'https://www.googleapis.com/auth/gmail.send']

class GmailService:
    def __init__(self, credentials_file='credentials.json', token_file='token.json'):
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.service = None
        self.logger = logging.getLogger(__name__)
        
    def authenticate(self):
        """Authenticate with Gmail API"""
        creds = None
        
        # Load existing token
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, SCOPES)
        
        # If no valid credentials, get new ones
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_file):
                    raise FileNotFoundError(f"Gmail credentials file not found: {self.credentials_file}")
                
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES)
                creds = flow.run_local_server(port=0)
            
            # Save credentials for next run
            with open(self.token_file, 'w') as token:
                token.write(creds.to_json())
        
        self.service = build('gmail', 'v1', credentials=creds)
        return True
    
    def get_messages(self, query='', max_results=10):
        """Get messages from Gmail based on query"""
        try:
            if not self.service:
                self.authenticate()
            
            results = self.service.users().messages().list(
                userId='me', q=query, maxResults=max_results).execute()
            messages = results.get('messages', [])
            
            return messages
        except Exception as e:
            self.logger.error(f"Error getting messages: {str(e)}")
            return []
    
    def get_message_details(self, message_id):
        """Get detailed information about a specific message"""
        try:
            if not self.service:
                self.authenticate()
            
            message = self.service.users().messages().get(
                userId='me', id=message_id, format='full').execute()
            
            # Extract message details
            payload = message['payload']
            headers = payload.get('headers', [])
            
            # Get subject, sender, date
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), '')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), '')
            date = next((h['value'] for h in headers if h['name'] == 'Date'), '')
            
            # Get message body
            body = self._extract_message_body(payload)
            
            return {
                'id': message_id,
                'subject': subject,
                'sender': sender,
                'date': date,
                'body': body,
                'thread_id': message.get('threadId', ''),
                'label_ids': message.get('labelIds', [])
            }
        except Exception as e:
            self.logger.error(f"Error getting message details: {str(e)}")
            return None
    
    def _extract_message_body(self, payload):
        """Extract the body text from message payload"""
        body = ""
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    data = part['body']['data']
                    body = base64.urlsafe_b64decode(data).decode('utf-8')
                    break
                elif part['mimeType'] == 'text/html':
                    data = part['body']['data']
                    body = base64.urlsafe_b64decode(data).decode('utf-8')
        else:
            if payload['mimeType'] == 'text/plain':
                data = payload['body']['data']
                body = base64.urlsafe_b64decode(data).decode('utf-8')
        
        return body
    
    def send_email(self, to_email, subject, body, reply_to_message_id=None):
        """Send an email"""
        try:
            if not self.service:
                self.authenticate()
            
            # Create message
            message = MIMEText(body)
            message['to'] = to_email
            message['subject'] = subject
            
            # If replying to a message, add reference headers
            if reply_to_message_id:
                original_message = self.get_message_details(reply_to_message_id)
                if original_message:
                    message['In-Reply-To'] = f"<{reply_to_message_id}@gmail.com>"
                    message['References'] = f"<{reply_to_message_id}@gmail.com>"
            
            # Encode message
            raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode('utf-8')
            
            # Send message
            send_message = self.service.users().messages().send(
                userId='me', body={'raw': raw_message}).execute()
            
            self.logger.info(f"Email sent successfully. Message ID: {send_message['id']}")
            return send_message['id']
            
        except Exception as e:
            self.logger.error(f"Error sending email: {str(e)}")
            return None
    
    def check_for_new_emails(self, subject_keywords, content_keywords, sender_email=None):
        """Check for new emails matching criteria"""
        try:
            # Build query
            query_parts = []
            
            # Add subject keywords
            if subject_keywords:
                subject_query = ' OR '.join([f'subject:"{keyword}"' for keyword in subject_keywords])
                query_parts.append(f"({subject_query})")
            
            # Add sender filter
            if sender_email:
                query_parts.append(f'from:{sender_email}')
            
            # Add unread filter
            query_parts.append('is:unread')
            
            query = ' '.join(query_parts)
            self.logger.info(f"Searching with query: {query}")
            
            # Get messages
            messages = self.get_messages(query=query, max_results=50)
            
            matching_messages = []
            for msg in messages:
                details = self.get_message_details(msg['id'])
                if details:
                    # Check content keywords
                    if content_keywords:
                        body_lower = details['body'].lower()
                        if any(keyword.lower() in body_lower for keyword in content_keywords):
                            matching_messages.append(details)
                    else:
                        matching_messages.append(details)
            
            return matching_messages
            
        except Exception as e:
            self.logger.error(f"Error checking for new emails: {str(e)}")
            return []
    
    def mark_as_read(self, message_id):
        """Mark a message as read"""
        try:
            if not self.service:
                self.authenticate()
            
            self.service.users().messages().modify(
                userId='me', 
                id=message_id, 
                body={'removeLabelIds': ['UNREAD']}
            ).execute()
            
            return True
        except Exception as e:
            self.logger.error(f"Error marking message as read: {str(e)}")
            return False

