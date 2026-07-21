from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app.user import user_bp
from app.models import User, Equipment, Reservation
from app.extensions import db
from datetime import datetime

@user_bp.route('/profil', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name')
        current_user.phone_number = request.form.get('phone_number')
        current_user.study_program = request.form.get('study_program')
        current_user.class_name = request.form.get('class_name')
        
        semester = request.form.get('semester')
        if semester:
            current_user.semester = int(semester)
            
        db.session.commit()
        flash('Profil berhasil diperbarui.', 'success')
        return redirect(url_for('user.profile'))
        
    return render_template('user/profile.html')

@user_bp.route('/ubah-password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        old_password = request.form.get('old_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if not current_user.check_password(old_password):
            flash('Password lama tidak sesuai.', 'danger')
        elif new_password != confirm_password:
            flash('Konfirmasi password baru tidak cocok.', 'danger')
        elif len(new_password) < 6:
            flash('Password baru minimal 6 karakter.', 'danger')
        else:
            current_user.set_password(new_password)
            db.session.commit()
            flash('Password berhasil diubah.', 'success')
            return redirect(url_for('user.profile'))
            
    return render_template('user/change_password.html')

@user_bp.route('/reservasi/<int:equipment_id>', methods=['GET', 'POST'])
@login_required
def reserve(equipment_id):
    if current_user.user_type == 'Admin':
        flash('Admin tidak dapat membuat reservasi.', 'warning')
        return redirect(url_for('public.equipment_list'))
        
    equipment = Equipment.query.get_or_404(equipment_id)
    
    if equipment.available_stock <= 0:
        flash('Maaf, stok peralatan ini sedang habis.', 'danger')
        return redirect(url_for('public.equipment_list'))
        
    if request.method == 'POST':
        quantity = int(request.form.get('quantity', 1))
        
        if quantity > equipment.available_stock:
            flash(f'Jumlah melebihi stok yang tersedia ({equipment.available_stock}).', 'danger')
            return render_template('user/reserve.html', equipment=equipment)
            
        try:
            borrow_time = datetime.strptime(request.form.get('borrow_time'), '%Y-%m-%dT%H:%M')
            return_time = datetime.strptime(request.form.get('return_time'), '%Y-%m-%dT%H:%M')
            
            if return_time <= borrow_time:
                flash('Waktu pengembalian harus setelah waktu peminjaman.', 'danger')
                return render_template('user/reserve.html', equipment=equipment)
                
            reservation = Reservation(
                user_id=current_user.id,
                equipment_id=equipment.id,
                quantity=quantity,
                course=request.form.get('course'),
                lecturer=request.form.get('lecturer'),
                borrow_time=borrow_time,
                return_time=return_time,
                purpose=request.form.get('purpose')
            )
            
            db.session.add(reservation)
            db.session.commit()
            flash('Reservasi berhasil dibuat dan menunggu persetujuan.', 'success')
            return redirect(url_for('user.reservations'))
            
        except ValueError:
            flash('Format tanggal/waktu tidak valid.', 'danger')
            
    return render_template('user/reserve.html', equipment=equipment)

@user_bp.route('/riwayat-reservasi')
@login_required
def reservations():
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config.get('ITEMS_PER_PAGE', 10)
    
    pagination = Reservation.query.filter_by(user_id=current_user.id)\
        .order_by(Reservation.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
        
    return render_template('user/reservations.html', 
                         reservations=pagination.items,
                         pagination=pagination)

@user_bp.route('/reservasi/detail/<int:id>')
@login_required
def reservation_detail(id):
    reservation = Reservation.query.get_or_404(id)
    
    if reservation.user_id != current_user.id and current_user.user_type != 'Admin':
        flash('Anda tidak memiliki akses ke reservasi ini.', 'danger')
        return redirect(url_for('user.reservations'))
        
    return render_template('user/reservation_detail.html', reservation=reservation)
