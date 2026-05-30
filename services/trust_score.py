from models import db
from models.user import User

def increase_trust_score(user_id, amount=5):
    """Increase user trust score upon verified actions."""
    user = User.query.get(user_id)
    if user:
        user.trust_score += amount
        if user.trust_score > 100:
            user.trust_score = 100
        db.session.commit()
        return True
    return False

def decrease_trust_score(user_id, amount=10):
    """Decrease user trust score for false/spam reports."""
    user = User.query.get(user_id)
    if user:
        user.trust_score -= amount
        if user.trust_score < 0:
            user.trust_score = 0
        db.session.commit()
        return True
    return False
