from flask import render_template, request, current_app
from app.public import public_bp
from app.models import Equipment, Category


@public_bp.route('/')
def index():
    """Homepage — hero section with equipment overview."""
    equipment_count = Equipment.query.filter_by(status='Tersedia').count()
    categories = Category.query.all()
    latest_equipment = Equipment.query.order_by(Equipment.created_at.desc()).limit(6).all()
    return render_template(
        'public/index.html',
        equipment_count=equipment_count,
        categories=categories,
        latest_equipment=latest_equipment,
    )


@public_bp.route('/peralatan')
def equipment_list():
    """Public equipment listing with search, filter, and pagination."""
    page = request.args.get('page', 1, type=int)
    per_page = current_app.config.get('ITEMS_PER_PAGE', 10)
    search = request.args.get('q', '', type=str).strip()
    category_id = request.args.get('category', 0, type=int)

    query = Equipment.query

    # Search by name or brand
    if search:
        query = query.filter(
            Equipment.name.ilike(f'%{search}%') | Equipment.brand.ilike(f'%{search}%')
        )

    # Filter by category
    if category_id:
        query = query.filter_by(category_id=category_id)

    query = query.order_by(Equipment.name.asc())
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    categories = Category.query.order_by(Category.name).all()

    return render_template(
        'public/equipment.html',
        items=pagination.items,
        pagination=pagination,
        categories=categories,
        search=search,
        category_id=category_id,
    )
