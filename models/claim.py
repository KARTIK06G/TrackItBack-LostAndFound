from models import db

class Claim(db.Model):
    __tablename__ = 'claims'

    id = db.Column(db.Integer, primary_key=True)
    item_id = db.Column(db.Integer, db.ForeignKey('items.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='pending') # 'pending', 'approved', 'rejected'
    verification_token = db.Column(db.String(20), nullable=True)
    handover_status = db.Column(db.String(20), default='pending') # 'pending', 'returned'
