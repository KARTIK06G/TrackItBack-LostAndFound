from models import db
from models.user import User

def add_points_for_posting(user_id):
    """Add 5 points for posting a found item."""
    user = User.query.get(user_id)
    if user:
        user.points += 5
        db.session.commit()
        return True
    return False

def add_points_for_return(user_id):
    """Add 10 points for successfully returning an item."""
    user = User.query.get(user_id)
    if user:
        user.points += 10
        db.session.commit()
        return True
    return False

def get_user_badge(points):
    """Return a simple badge title based on points."""
    if points >= 100:
        return "Diamond Helper"
    elif points >= 50:
        return "Gold Helper"
    elif points >= 20:
        return "Silver Helper"
    elif points >= 5:
        return "Bronze Helper"
    else:
        return "Newcomer"
