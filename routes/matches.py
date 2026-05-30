from flask import Blueprint, render_template, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models.item import Item
from services.matching import get_matches_for_item

matches_bp = Blueprint('matches', __name__)

@matches_bp.route('/matches/<int:item_id>')
@login_required
def view_matches(item_id):
    item = Item.query.get_or_404(item_id)
    
    if item.user_id != current_user.id:
        flash('You can only view matches for your own items.', 'error')
        return redirect(url_for('items.dashboard'))
        
    matches = get_matches_for_item(item_id, threshold=0.1)
    
    return render_template('matches.html', item=item, matches=matches)

@matches_bp.route('/api/matches/check')
@login_required
def check_recent_matches():
    """
    Real-Time Notification Engine API:
    Scans the database for high-confidence (> 70%) multimodal AI matches across all reported active items.
    Used for front-end push notification slide-in toasts.
    """
    try:
        # Find active items of the logged in user
        active_items = Item.query.filter_by(user_id=current_user.id).filter(Item.status != 'returned').all()
        
        for item in active_items:
            # Look for matches above 70% confidence threshold
            matches = get_matches_for_item(item.id, threshold=70.0)
            if matches:
                best_match = matches[0]
                return jsonify({
                    'has_match': True,
                    'item_id': item.id,
                    'item_title': item.title,
                    'match_title': best_match['item'].title,
                    'score': best_match['score']
                })
                
        return jsonify({'has_match': False})
    except Exception as e:
        print(f"[Notification Engine] Check error: {e}")
        return jsonify({'has_match': False})
