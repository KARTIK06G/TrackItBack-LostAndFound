from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from models import db
from models.item import Item
from models.user import User

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not getattr(current_user, 'is_admin', False):
            flash('Unauthorized! Admin access required.', 'error')
            return redirect(url_for('items.dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@admin_bp.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    # Fetch all items with status == 'pending' for moderation
    pending_items = Item.query.filter_by(status='pending').order_by(Item.date.desc()).all()
    
    # ------------------ ANALYTICS ENGINE ------------------
    total_items = Item.query.count()
    total_lost = Item.query.filter_by(type='lost').count()
    total_found = Item.query.filter_by(type='found').count()
    total_returned = Item.query.filter_by(status='returned').count()
    total_users = User.query.count()
    
    recovery_rate = round((total_returned / total_items * 100), 1) if total_items > 0 else 0.0
    
    # Dynamic Heuristic Category Aggregation
    categories = {'Electronics': 0, 'Documents': 0, 'Personal Items': 0, 'Clothing': 0}
    all_items = Item.query.all()
    for item in all_items:
        text = f"{item.title} {item.description}".lower()
        if any(w in text for w in ['phone', 'laptop', 'charger', 'earbuds', 'headphones', 'camera', 'tablet', 'mobile']):
            categories['Electronics'] += 1
        elif any(w in text for w in ['id', 'passport', 'wallet', 'card', 'license', 'document', 'aadhaar', 'pan']):
            categories['Documents'] += 1
        elif any(w in text for w in ['keys', 'glasses', 'watch', 'ring', 'bag', 'backpack', 'purse', 'umbrella']):
            categories['Personal Items'] += 1
        elif any(w in text for w in ['jacket', 'sweater', 'coat', 'hat', 'shoes', 'shirt', 'cap']):
            categories['Clothing'] += 1
            
    stats = {
        'total_items': total_items,
        'total_lost': total_lost,
        'total_found': total_found,
        'total_returned': total_returned,
        'total_users': total_users,
        'recovery_rate': recovery_rate,
        'cat_electronics': categories['Electronics'],
        'cat_documents': categories['Documents'],
        'cat_personal': categories['Personal Items'],
        'cat_clothing': categories['Clothing']
    }
    
    return render_template('admin_dashboard.html', items=pending_items, stats=stats)

@admin_bp.route('/admin/approve/<int:item_id>', methods=['POST'])
@login_required
@admin_required
def approve_item(item_id):
    item = Item.query.get_or_404(item_id)
    item.status = 'approved'
    db.session.commit()
    flash(f"Post '{item.title}' has been successfully approved and went up!", "success")
    return redirect(url_for('admin.admin_dashboard'))

@admin_bp.route('/admin/reject/<int:item_id>', methods=['POST'])
@login_required
@admin_required
def reject_item(item_id):
    item = Item.query.get_or_404(item_id)
    item.status = 'rejected'
    db.session.commit()
    flash(f"Post '{item.title}' has been marked as rejected and went down.", "info")
    return redirect(url_for('admin.admin_dashboard'))
