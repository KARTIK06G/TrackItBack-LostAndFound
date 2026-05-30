import random
from flask import Blueprint, redirect, url_for, flash, request, render_template
from flask_login import login_required, current_user
from models import db
from models.claim import Claim
from models.item import Item
from services.gamification import add_points_for_return
from services.trust_score import increase_trust_score, decrease_trust_score

claims_bp = Blueprint('claims', __name__)

@claims_bp.route('/claim/<int:item_id>', methods=['POST'])
@login_required
def claim_item(item_id):
    item = Item.query.get_or_404(item_id)
    
    if item.user_id == current_user.id:
        flash('Security Violation: You cannot claim an item you reported.', 'error')
        return redirect(url_for('items.all_items'))
        
    # Spam / Fraud Protection: Limit active claims to 3 pending claims
    pending_claims_count = Claim.query.filter_by(user_id=current_user.id, status='pending').count()
    if pending_claims_count >= 3:
        flash('Security Warning: Anti-Fraud threshold exceeded! You have 3 pending claims. Please wait for moderation.', 'error')
        return redirect(url_for('items.all_items'))
        
    # Trust Score Check: Low trust score restriction
    if current_user.trust_score < 30:
        flash('Your Trust Score is below 30. You are restricted from making claims. Contact support to appeal.', 'error')
        return redirect(url_for('items.all_items'))

    existing_claim = Claim.query.filter_by(item_id=item_id, user_id=current_user.id).first()
    if existing_claim:
        flash('You have already claimed this item.', 'info')
        return redirect(url_for('items.all_items'))

    new_claim = Claim(item_id=item_id, user_id=current_user.id)
    db.session.add(new_claim)
    db.session.commit()
    
    flash('Claim submitted successfully! The finder will coordinate verification.', 'success')
    return redirect(url_for('items.all_items'))

@claims_bp.route('/claim/approve/<int:claim_id>', methods=['POST'])
@login_required
def approve_claim(claim_id):
    claim = Claim.query.get_or_404(claim_id)
    item = claim.item
    
    if item.user_id != current_user.id:
        flash('Unauthorized action.', 'error')
        return redirect(url_for('items.dashboard'))
        
    # Set claim status as approved
    claim.status = 'approved'
    
    # Generate secure 8-character verification token for handover confirmation
    # Format: TIB-XXXX-XX
    token_code = f"TIB-{random.randint(1000, 9999)}-{random.randint(10, 99)}"
    claim.verification_token = token_code
    claim.handover_status = 'pending'
    
    db.session.commit()
    
    flash(f"Claim approved! Verification token '{token_code}' generated. Provide this or show the QR code during handover.", 'success')
    return redirect(url_for('items.dashboard'))

@claims_bp.route('/claim/handover/<string:token>', methods=['GET', 'POST'])
@login_required
def verify_handover(token):
    """
    Finder scans QR or enters token to verify that the lost item has been physically
    returned to the verified owner.
    """
    claim = Claim.query.filter_by(verification_token=token, status='approved', handover_status='pending').first()
    
    if not claim:
        flash('Invalid, expired, or already processed handover token.', 'error')
        return redirect(url_for('items.dashboard'))
        
    item = claim.item
    
    # Determine who is confirming: either finder or claimer (owner) can verify to complete
    if current_user.id != item.user_id and current_user.id != claim.user_id:
        flash('Unauthorized verification request.', 'error')
        return redirect(url_for('items.dashboard'))
        
    # Mark handover as returned
    claim.handover_status = 'returned'
    item.status = 'returned'  # Update item status to returned so it is closed
    
    # Award Points and increase Trust Score ON HANDOVER completion (Real Security)
    if item.type == 'found':
        # Finder returned the item successfully
        add_points_for_return(item.user_id)
        increase_trust_score(item.user_id, 15) # +15 for verified return
        increase_trust_score(claim.user_id, 5) # claimant gets a trust boost
    elif item.type == 'lost':
        # Claimer returned the lost item successfully
        add_points_for_return(claim.user_id)
        increase_trust_score(claim.user_id, 15)
        increase_trust_score(item.user_id, 5)
        
    db.session.commit()
    
    # Return a high-impact success screen with details
    return render_template('handover_success.html', claim=claim, item=item)

@claims_bp.route('/claim/handover-manual', methods=['POST'])
@login_required
def verify_handover_manual():
    token = request.form.get('token', '').strip()
    return redirect(url_for('claims.verify_handover', token=token))

@claims_bp.route('/claim/reject/<int:claim_id>', methods=['POST'])
@login_required
def reject_claim(claim_id):
    claim = Claim.query.get_or_404(claim_id)
    if claim.item.user_id != current_user.id:
        flash('Unauthorized action.', 'error')
        return redirect(url_for('items.dashboard'))
        
    claim.status = 'rejected'
    decrease_trust_score(claim.user_id, 10) # Heavy penalty for spam claims
    
    db.session.commit()
    flash('Claim marked as rejected. Spammer trust score penalized.', 'info')
    return redirect(url_for('items.dashboard'))
