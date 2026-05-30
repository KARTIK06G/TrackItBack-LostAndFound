import random
from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import login_user, logout_user, login_required, current_user
from models import db
from models.user import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('items.dashboard'))
        
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email address already exists.', 'error')
            return redirect(url_for('auth.register'))

        # College Email Domain Verification Check
        is_college_domain = email.lower().endswith('.edu') or 'college' in email.lower() or 'univ' in email.lower()
        
        # Determine if admin
        is_admin = 'admin' in email.lower()
        
        # Generate 6-Digit OTP
        otp = str(random.randint(100000, 999999))
        
        # Save details to session for verification
        session['pending_user'] = {
            'name': name,
            'email': email,
            'password': generate_password_hash(password, method='scrypt'),
            'is_admin': is_admin,
            'points': 10 if is_college_domain else 0  # Initial bonus for campus emails!
        }
        session['register_otp'] = otp
        
        # Loud simulation in console for Viva Demonstration
        print("\n" + "=" * 50)
        print(f"[SECURE AUTHENTICATION GATEWAY] SMTP-SIMULATOR")
        print(f"To User: {email}")
        print(f"Subject: TrackItBack Registration Verification OTP")
        print(f"Verification Code: {otp}")
        print("=" * 50 + "\n")
        
        flash(f'[DEBUG CONSOLE] Verification code sent to {email}! Code is {otp} (Shown in terminal).', 'info')
        return redirect(url_for('auth.verify_otp'))

    return render_template('register.html')

@auth_bp.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    if 'pending_user' not in session or 'register_otp' not in session:
        flash('No registration in progress. Please register first.', 'error')
        return redirect(url_for('auth.register'))
        
    if request.method == 'POST':
        entered_otp = request.form.get('otp')
        correct_otp = session.get('register_otp')
        
        if entered_otp == correct_otp:
            # OTP match! Commit the user to DB
            user_data = session['pending_user']
            
            new_user = User(
                name=user_data['name'],
                email=user_data['email'],
                password=user_data['password'],
                is_admin=user_data['is_admin'],
                points=user_data['points']
            )
            
            db.session.add(new_user)
            db.session.commit()
            
            # Clear registration sessions
            session.pop('pending_user', None)
            session.pop('register_otp', None)
            
            flash('University Identity Verified! Registration successful.', 'success')
            return redirect(url_for('auth.login'))
        else:
            flash('Invalid OTP code. Please check your credentials and try again.', 'error')
            
    return render_template('verify_otp.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('items.dashboard'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        remember = True if request.form.get('remember') else False

        user = User.query.filter_by(email=email).first()

        if not user or not check_password_hash(user.password, password):
            flash('Please check your login details and try again.', 'error')
            return redirect(url_for('auth.login'))

        login_user(user, remember=remember)
        return redirect(url_for('items.dashboard'))

    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))
