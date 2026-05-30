import os
from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app
from werkzeug.utils import secure_filename
from flask_login import login_required, current_user
from models import db
from models.item import Item
from services.gamification import add_points_for_posting, get_user_badge
from services.ai_matching import auto_tag_item

items_bp = Blueprint('items', __name__)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@items_bp.route('/dashboard')
@login_required
def dashboard():
    user_items = Item.query.filter_by(user_id=current_user.id).order_by(Item.date.desc()).all()
    badge = get_user_badge(current_user.points)
    
    # Fetch incoming claims (claims made by other users on my reported items)
    user_item_ids = [i.id for i in user_items]
    from models.claim import Claim
    
    incoming_pending = []
    incoming_approved = []
    
    if user_item_ids:
        incoming_pending = Claim.query.filter(Claim.item_id.in_(user_item_ids), Claim.status == 'pending').all()
        incoming_approved = Claim.query.filter(Claim.item_id.in_(user_item_ids), Claim.status == 'approved', Claim.handover_status == 'pending').all()
        
    # Fetch outgoing claims (claims made by ME on other people's items)
    my_claims = Claim.query.filter_by(user_id=current_user.id).all()
    
    return render_template('dashboard.html', 
                           items=user_items, 
                           badge=badge, 
                           incoming_pending=incoming_pending,
                           incoming_approved=incoming_approved,
                           my_claims=my_claims)

@items_bp.route('/post', methods=['GET', 'POST'])
@login_required
def post_item():
    if request.method == 'POST':
        title = request.form.get('title')
        description = request.form.get('description')
        location = request.form.get('location')
        item_type = request.form.get('type') # 'lost' or 'found'
        
        file = request.files.get('image')
        filename = None
        
        if file and hasattr(file, 'filename') and file.filename != '' and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
            file.save(file_path)

        tags = auto_tag_item(description)
        if tags:
            description += f"\n\n[AI Tags: {', '.join(tags)}]"

        latitude = request.form.get('latitude')
        longitude = request.form.get('longitude')
        lat_val = float(latitude) if latitude else None
        lng_val = float(longitude) if longitude else None

        new_item = Item(
            user_id=current_user.id,
            title=title,
            description=description,
            location=location,
            type=item_type,
            image_path=filename,
            latitude=lat_val,
            longitude=lng_val,
            status='pending'
        )
        db.session.add(new_item)
        db.session.commit()
        
        if item_type == 'found':
            add_points_for_posting(current_user.id)
            flash('Item posted successfully! You earned 5 points for posting a found item.', 'success')
        else:
            flash('Item posted successfully!', 'success')
            
        return redirect(url_for('items.dashboard'))

    return render_template('post_item.html')

@items_bp.route('/items')
@login_required
def all_items():
    item_type = request.args.get('type', 'all')
    q = request.args.get('q', '').strip()
    category = request.args.get('category', '').strip()
    radius_val = request.args.get('radius', '').strip()
    lat_val = request.args.get('lat', '').strip()
    lng_val = request.args.get('lng', '').strip()

    query = Item.query.filter_by(status='approved')
    if item_type in ['lost', 'found']:
        query = query.filter_by(type=item_type)
        
    items = query.order_by(Item.date.desc()).all()
    
    # 1. Text Keyword Filter
    if q:
        q_lower = q.lower()
        items = [i for i in items if q_lower in i.title.lower() or q_lower in i.description.lower()]
        
    # 2. Category Filter
    if category:
        cat_lower = category.lower()
        items = [i for i in items if cat_lower in f"{i.title} {i.description}".lower()]
        
    # 3. GIS Proximity Radius Filter (Haversine Distance <= radius in km)
    from services.matching import calculate_haversine_distance
    distance_radius_km = None
    if radius_val and lat_val and lng_val:
        try:
            distance_radius_km = float(radius_val)
            u_lat = float(lat_val)
            u_lng = float(lng_val)
            
            filtered_items = []
            for item in items:
                if item.latitude and item.longitude:
                    dist = calculate_haversine_distance(u_lat, u_lng, item.latitude, item.longitude)
                    if dist is not None and dist <= distance_radius_km:
                        # Save temp distance on item object to render in browse view
                        item.temp_distance = round(dist * 1000) if dist < 1.0 else round(dist, 1)
                        item.temp_distance_unit = 'm' if dist < 1.0 else 'km'
                        filtered_items.append(item)
            items = filtered_items
        except Exception as e:
            print(f"[GIS Search Engine] Filter error: {e}")
            
    return render_template('items.html', 
                           items=items, 
                           current_type=item_type,
                           q=q,
                           category=category,
                           radius=radius_val,
                           lat=lat_val,
                           lng=lng_val)
