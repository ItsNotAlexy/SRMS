from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from database.db_manager import db
from models.user import User

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/')
def index():
    if 'user_id' in session:
        if session.get('role') in ('technician', 'admin'):
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('tickets.index'))
    return redirect(url_for('auth.login'))

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('auth.index'))

    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        user = User.query.filter_by(email=email).first()

        if not user or not user.check_password(password):
            flash('Invalid email or password.', 'danger')
            return render_template('auth/login.html')

        session['user_id'] = user.id
        session['full_name'] = user.full_name
        session['role'] = user.role

        flash(f'Welcome back, {user.full_name}!', 'success')
        return redirect(url_for('auth.index'))

    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))