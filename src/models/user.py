from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import string
import random

db = SQLAlchemy()

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    lastname = db.Column(db.String(100), nullable=False)
    gender = db.Column(db.String(10), nullable=False)  # 'male' or 'female'
    birthdate = db.Column(db.String(20), nullable=False)  # ISO format
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    referrer_link = db.Column(db.String(20), nullable=True)  # Code du lien viral d'origine
    
    # Relations
    test_results = db.relationship('TestResult', backref='user', lazy=True)
    viral_links = db.relationship('ViralLink', backref='creator', lazy=True)

    def __repr__(self):
        return f'<User {self.name} {self.lastname}>'

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'lastname': self.lastname,
            'gender': self.gender,
            'birthdate': self.birthdate,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'referrer_link': self.referrer_link
        }

class TestResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    target_name_1 = db.Column(db.String(100), nullable=False)
    target_name_2 = db.Column(db.String(100), nullable=False)
    target_name_3 = db.Column(db.String(100), nullable=False)
    percentage_1 = db.Column(db.Integer, nullable=False)  # 0-100
    percentage_2 = db.Column(db.Integer, nullable=False)  # 0-100
    percentage_3 = db.Column(db.Integer, nullable=False)  # 0-100
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<TestResult {self.user_id}>'

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'target_name_1': self.target_name_1,
            'target_name_2': self.target_name_2,
            'target_name_3': self.target_name_3,
            'percentage_1': self.percentage_1,
            'percentage_2': self.percentage_2,
            'percentage_3': self.percentage_3,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class ViralLink(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    creator_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    unique_code = db.Column(db.String(20), unique=True, nullable=False)
    clicks = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    link_clicks = db.relationship('LinkClick', backref='viral_link', lazy=True)

    @staticmethod
    def generate_unique_code():
        """Génère un code unique de 8 caractères"""
        while True:
            code = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
            if not ViralLink.query.filter_by(unique_code=code).first():
                return code

    def __repr__(self):
        return f'<ViralLink {self.unique_code}>'

    def to_dict(self):
        return {
            'id': self.id,
            'creator_user_id': self.creator_user_id,
            'unique_code': self.unique_code,
            'clicks': self.clicks,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class LinkClick(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    viral_link_id = db.Column(db.Integer, db.ForeignKey('viral_link.id'), nullable=False)
    visitor_user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=True)
    clicked_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<LinkClick {self.viral_link_id}>'

    def to_dict(self):
        return {
            'id': self.id,
            'viral_link_id': self.viral_link_id,
            'visitor_user_id': self.visitor_user_id,
            'clicked_at': self.clicked_at.isoformat() if self.clicked_at else None
        }

