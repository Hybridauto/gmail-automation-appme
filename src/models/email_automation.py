from src.models.user import db
from datetime import datetime
import json

class EmailMonitor(db.Model):
    """Model for tracking email monitoring configuration"""
    id = db.Column(db.Integer, primary_key=True)
    subject_keywords = db.Column(db.Text, nullable=False)  # JSON string of keywords
    content_keywords = db.Column(db.Text, nullable=False)  # JSON string of keywords
    stepmom_email = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_subject_keywords(self):
        return json.loads(self.subject_keywords) if self.subject_keywords else []
    
    def set_subject_keywords(self, keywords):
        self.subject_keywords = json.dumps(keywords)
    
    def get_content_keywords(self):
        return json.loads(self.content_keywords) if self.content_keywords else []
    
    def set_content_keywords(self, keywords):
        self.content_keywords = json.dumps(keywords)

class PendingEmail(db.Model):
    """Model for emails pending human approval"""
    id = db.Column(db.Integer, primary_key=True)
    original_email_id = db.Column(db.String(255), nullable=False)  # Gmail message ID
    original_subject = db.Column(db.Text, nullable=False)
    original_content = db.Column(db.Text, nullable=False)
    original_sender = db.Column(db.String(255), nullable=False)
    
    # Generated response details
    responding_character = db.Column(db.String(50), nullable=False)  # Gracie, Willa, Cash, Zane
    generated_subject = db.Column(db.Text, nullable=False)
    generated_content = db.Column(db.Text, nullable=False)
    
    # Approval status
    status = db.Column(db.String(20), default='pending')  # pending, approved, rejected, sent
    admin_notes = db.Column(db.Text)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    reviewed_at = db.Column(db.DateTime)
    sent_at = db.Column(db.DateTime)
    
    def to_dict(self):
        return {
            'id': self.id,
            'original_email_id': self.original_email_id,
            'original_subject': self.original_subject,
            'original_content': self.original_content,
            'original_sender': self.original_sender,
            'responding_character': self.responding_character,
            'generated_subject': self.generated_subject,
            'generated_content': self.generated_content,
            'status': self.status,
            'admin_notes': self.admin_notes,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'reviewed_at': self.reviewed_at.isoformat() if self.reviewed_at else None,
            'sent_at': self.sent_at.isoformat() if self.sent_at else None
        }

class CharacterProfile(db.Model):
    """Model for storing character personalities and traits"""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), unique=True, nullable=False)
    age = db.Column(db.String(20), nullable=False)
    personality_traits = db.Column(db.Text, nullable=False)  # JSON string
    relationship_to_stepmom = db.Column(db.Text, nullable=False)
    typical_interests = db.Column(db.Text, nullable=False)  # JSON string
    communication_style = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_personality_traits(self):
        return json.loads(self.personality_traits) if self.personality_traits else []
    
    def set_personality_traits(self, traits):
        self.personality_traits = json.dumps(traits)
    
    def get_typical_interests(self):
        return json.loads(self.typical_interests) if self.typical_interests else []
    
    def set_typical_interests(self, interests):
        self.typical_interests = json.dumps(interests)

class EmailLog(db.Model):
    """Model for logging all email activities"""
    id = db.Column(db.Integer, primary_key=True)
    email_id = db.Column(db.String(255), nullable=False)
    action = db.Column(db.String(50), nullable=False)  # received, generated, approved, sent, failed
    character = db.Column(db.String(50))
    details = db.Column(db.Text)  # JSON string with additional details
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_details(self):
        return json.loads(self.details) if self.details else {}
    
    def set_details(self, details_dict):
        self.details = json.dumps(details_dict)

