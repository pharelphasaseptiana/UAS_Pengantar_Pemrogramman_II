from flask import render_template, redirect, url_for, flash, request, current_app
from flask_login import login_required, current_user
from app.admin import admin_bp
from app.models import User, Equipment, Category, Reservation
from app.extensions import db
from functools import wraps
from sqlalchemy import func
import json

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.user_type != 'Admin':
            flash('Anda tidak memiliki izin untuk mengakses halaman ini.', 'danger')
            return redirect(url_for('public.index'))
        return f(*args, **kwargs)
    return decorated_function

# ==========================================
# DASHBOARD
# ==========================================
@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    # Basic Stats
    total_equipment = Equipment.query.count()
    total_stock = db.session.query(func.sum(Equipment.stock)).scalar() or 0
    
    # Calculate available stock (total stock - approved but not returned)
    borrowed_qty = db.session.query(func.sum(Reservation.quantity))\
        .filter(Reservation.status == 'Disetujui').scalar() or 0
    available_stock = total_stock - borrowed_qty
    
    # Reservation Stats
    waiting_reservations = Reservation.query.filter_by(status='Menunggu').count()
    approved_reservations = Reservation.query.filter_by(status='Disetujui').count()
    rejected_reservations = Reservation.query.filter_by(status='Ditolak').count()
    returned_reservations = Reservation.query.filter_by(status='Dikembalikan').count()
    
    # Chart Data: Reservations by Category
    cat_stats = db.session.query(
        Category.name, 
        func.count(Reservation.id)
    ).join(Equipment, Equipment.category_id == Category.id)\
     .join(Reservation, Reservation.equipment_id == Equipment.id)\
     .group_by(Category.name).all()
     
    cat_labels = [str(c[0]) for c in cat_stats]
    cat_data = [int(c[1]) for c in cat_stats]
    
    # Chart Data: Most Borrowed Equipment
    eq_stats = db.session.query(
        Equipment.name,
        func.count(Reservation.id)
    ).join(Reservation, Reservation.equipment_id == Equipment.id)\
     .group_by(Equipment.name)\
     .order_by(func.count(Reservation.id).desc())\
     .limit(5).all()
     
    eq_labels = [str(e[0]) for e in eq_stats]
    eq_data = [int(e[1]) for e in eq_stats]
    
    # Recent Reservations
    recent_reservations = Reservation.query.order_by(Reservation.created_at.desc()).limit(5).all()
    
    return render_template('admin/dashboard.html',
                           total_equipment=total_equipment,
                           total_stock=total_stock,
                           available_stock=available_stock,
                           borrowed_qty=borrowed_qty,
                           waiting_reservations=waiting_reservations,
                           approved_reservations=approved_reservations,
                           rejected_reservations=rejected_reservations,
                           returned_reservations=returned_reservations,
                           recent_reservations=recent_reservations,
                           cat_labels=json.dumps(cat_labels),
                           cat_data=json.dumps(cat_data),
                           eq_labels=json.dumps(eq_labels),
                           eq_data=json.dumps(eq_data))

# ==========================================
# EQUIPMENT CRUD
# ==========================================
@admin_bp.route('/peralatan')
@login_required
@admin_required
def equipment_list():
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config.get('ITEMS_PER_PAGE', 10)
    
    pagination = Equipment.query.order_by(Equipment.name.asc())\
        .paginate(page=page, per_page=per_page, error_out=False)
        
    return render_template('admin/equipment_list.html', 
                         items=pagination.items,
                         pagination=pagination)

@admin_bp.route('/peralatan/tambah', methods=['GET', 'POST'])
@login_required
@admin_required
def equipment_add():
    categories = Category.query.all()
    if not categories:
        flash('Tambahkan kategori terlebih dahulu sebelum menambahkan peralatan.', 'warning')
        return redirect(url_for('admin.category_add'))
        
    if request.method == 'POST':
        item = Equipment(
            name=request.form.get('name'),
            brand=request.form.get('brand'),
            category_id=int(request.form.get('category_id')),
            stock=int(request.form.get('stock', 0)),
            condition=request.form.get('condition'),
            location=request.form.get('location'),
            status=request.form.get('status')
        )
        db.session.add(item)
        db.session.commit()
        flash('Peralatan berhasil ditambahkan.', 'success')
        return redirect(url_for('admin.equipment_list'))
        
    return render_template('admin/equipment_form.html', categories=categories, title="Tambah Peralatan")

@admin_bp.route('/peralatan/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def equipment_edit(id):
    item = Equipment.query.get_or_404(id)
    categories = Category.query.all()
    
    if request.method == 'POST':
        item.name = request.form.get('name')
        item.brand = request.form.get('brand')
        item.category_id = int(request.form.get('category_id'))
        item.stock = int(request.form.get('stock', 0))
        item.condition = request.form.get('condition')
        item.location = request.form.get('location')
        item.status = request.form.get('status')
        
        db.session.commit()
        flash('Peralatan berhasil diperbarui.', 'success')
        return redirect(url_for('admin.equipment_list'))
        
    return render_template('admin/equipment_form.html', item=item, categories=categories, title="Edit Peralatan")

@admin_bp.route('/peralatan/hapus/<int:id>', methods=['POST'])
@login_required
@admin_required
def equipment_delete(id):
    item = Equipment.query.get_or_404(id)
    if item.reservations:
        flash('Tidak dapat menghapus peralatan yang memiliki riwayat reservasi.', 'danger')
    else:
        db.session.delete(item)
        db.session.commit()
        flash('Peralatan berhasil dihapus.', 'success')
    return redirect(url_for('admin.equipment_list'))

# ==========================================
# CATEGORY CRUD
# ==========================================
@admin_bp.route('/kategori')
@login_required
@admin_required
def category_list():
    categories = Category.query.order_by(Category.name.asc()).all()
    return render_template('admin/category_list.html', categories=categories)

@admin_bp.route('/kategori/tambah', methods=['GET', 'POST'])
@login_required
@admin_required
def category_add():
    if request.method == 'POST':
        name = request.form.get('name')
        if Category.query.filter_by(name=name).first():
            flash(f'Kategori dengan nama "{name}" sudah ada.', 'danger')
        else:
            category = Category(
                name=name,
                description=request.form.get('description')
            )
            db.session.add(category)
            db.session.commit()
            flash('Kategori berhasil ditambahkan.', 'success')
            return redirect(url_for('admin.category_list'))
            
    return render_template('admin/category_form.html', title="Tambah Kategori")

@admin_bp.route('/kategori/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def category_edit(id):
    category = Category.query.get_or_404(id)
    
    if request.method == 'POST':
        name = request.form.get('name')
        existing = Category.query.filter_by(name=name).first()
        if existing and existing.id != category.id:
            flash(f'Kategori dengan nama "{name}" sudah ada.', 'danger')
        else:
            category.name = name
            category.description = request.form.get('description')
            db.session.commit()
            flash('Kategori berhasil diperbarui.', 'success')
            return redirect(url_for('admin.category_list'))
            
    return render_template('admin/category_form.html', category=category, title="Edit Kategori")

@admin_bp.route('/kategori/hapus/<int:id>', methods=['POST'])
@login_required
@admin_required
def category_delete(id):
    category = Category.query.get_or_404(id)
    if category.equipments:
        flash('Tidak dapat menghapus kategori yang masih memiliki peralatan terkait.', 'danger')
    else:
        db.session.delete(category)
        db.session.commit()
        flash('Kategori berhasil dihapus.', 'success')
    return redirect(url_for('admin.category_list'))

# ==========================================
# RESERVATION MANAGEMENT
# ==========================================
@admin_bp.route('/reservasi')
@login_required
@admin_required
def reservation_list():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '')
    per_page = current_app.config.get('ITEMS_PER_PAGE', 10)
    
    query = Reservation.query
    if status_filter:
        query = query.filter_by(status=status_filter)
        
    pagination = query.order_by(Reservation.created_at.desc())\
        .paginate(page=page, per_page=per_page, error_out=False)
        
    return render_template('admin/reservation_list.html', 
                         reservations=pagination.items,
                         pagination=pagination,
                         status_filter=status_filter)

@admin_bp.route('/reservasi/detail/<int:id>')
@login_required
@admin_required
def reservation_detail(id):
    reservation = Reservation.query.get_or_404(id)
    return render_template('admin/reservation_detail.html', reservation=reservation)

@admin_bp.route('/reservasi/setujui/<int:id>', methods=['POST'])
@login_required
@admin_required
def reservation_approve(id):
    reservation = Reservation.query.get_or_404(id)
    if reservation.status == 'Menunggu':
        # Check stock again before approving
        if reservation.equipment.available_stock >= reservation.quantity:
            reservation.status = 'Disetujui'
            db.session.commit()
            flash('Reservasi berhasil disetujui.', 'success')
        else:
            flash(f'Stok tidak mencukupi untuk disetujui. Tersedia: {reservation.equipment.available_stock}', 'danger')
    return redirect(url_for('admin.reservation_detail', id=id))

@admin_bp.route('/reservasi/tolak/<int:id>', methods=['POST'])
@login_required
@admin_required
def reservation_reject(id):
    reservation = Reservation.query.get_or_404(id)
    if reservation.status == 'Menunggu':
        reservation.status = 'Ditolak'
        reservation.reject_reason = request.form.get('reject_reason', 'Tidak ada alasan.')
        db.session.commit()
        flash('Reservasi telah ditolak.', 'success')
    return redirect(url_for('admin.reservation_detail', id=id))

@admin_bp.route('/reservasi/kembali/<int:id>', methods=['POST'])
@login_required
@admin_required
def reservation_return(id):
    reservation = Reservation.query.get_or_404(id)
    if reservation.status == 'Disetujui':
        reservation.status = 'Dikembalikan'
        db.session.commit()
        flash('Peralatan telah dikonfirmasi kembali.', 'success')
    return redirect(url_for('admin.reservation_detail', id=id))

# ==========================================
# REPORTS
# ==========================================
@admin_bp.route('/laporan')
@login_required
@admin_required
def reports():
    # User Statistics
    user_stats = db.session.query(
        User.user_type, 
        func.count(User.id)
    ).group_by(User.user_type).all()
    
    # Equipment Status Report
    equip_stats = db.session.query(
        Equipment.condition,
        func.count(Equipment.id)
    ).group_by(Equipment.condition).all()
    
    return render_template('admin/reports.html', 
                         user_stats=user_stats,
                         equip_stats=equip_stats)
