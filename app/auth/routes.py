from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user
from app.auth import auth_bp
from app.models import User
from app.extensions import db

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.user_type == 'Admin':
            return redirect(url_for('admin.dashboard'))
        return redirect(url_for('public.index'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user)
            flash('Login berhasil.', 'success')
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            if user.user_type == 'Admin':
                return redirect(url_for('admin.dashboard'))
            return redirect(url_for('public.index'))
        else:
            flash('Login gagal. Periksa kembali email dan password Anda.', 'danger')
            
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('public.index'))
        
    if request.method == 'POST':
        identifier = request.form.get('identifier')
        full_name = request.form.get('full_name')
        email = request.form.get('email')
        password = request.form.get('password')
        user_type = request.form.get('user_type')
        
        # Server-side validation
        if not identifier or not full_name or not email or not password or not user_type:
            flash('Semua field wajib diisi.', 'danger')
            return redirect(url_for('auth.register'))
            
        if User.query.filter_by(email=email).first():
            flash('Alamat email sudah terdaftar.', 'danger')
            return redirect(url_for('auth.register'))
            
        if User.query.filter_by(identifier=identifier).first():
            flash('NIM/NIDN sudah terdaftar.', 'danger')
            return redirect(url_for('auth.register'))
            
        semester = request.form.get('semester')
        
        user = User(
            identifier=identifier,
            full_name=full_name,
            email=email,
            user_type=user_type,
            phone_number=request.form.get('phone_number', ''),
            study_program=request.form.get('study_program', ''),
            semester=int(semester) if semester else None,
            class_name=request.form.get('class_name', '')
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash('Pendaftaran berhasil. Silakan login.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('auth/register.html')

@auth_bp.route('/logout')
def logout():
    logout_user()
    flash('Anda telah berhasil keluar.', 'info')
    return redirect(url_for('public.index'))
