from models import db
from flask_login import UserMixin

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    trust_score = db.Column(db.Integer, default=50) # Starting trust score
    points = db.Column(db.Integer, default=0)
    is_admin = db.Column(db.Boolean, default=False)
    
    # Relationships
    items = db.relationship('Item', backref='author', lazy=True)
    claims = db.relationship('Claim', backref='claimer', lazy=True)
