from datetime import datetime
from app.extensions import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


class User(db.Model, UserMixin):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    identifier = db.Column(db.String(50), unique=True, nullable=False)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    user_type = db.Column(db.String(20), nullable=False, default='Student')
    study_program = db.Column(db.String(100), nullable=True)
    semester = db.Column(db.Integer, nullable=True)
    class_name = db.Column(db.String(50), nullable=True)
    phone_number = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    reservations = db.relationship('Reservation', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255), nullable=True)

    equipments = db.relationship('Equipment', backref='category', lazy=True)


class Equipment(db.Model):
    __tablename__ = 'equipment'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    brand = db.Column(db.String(100), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=False)
    stock = db.Column(db.Integer, default=0, nullable=False)
    condition = db.Column(db.String(50), nullable=False, default='Baik')
    location = db.Column(db.String(100), nullable=True)
    status = db.Column(db.String(50), nullable=False, default='Tersedia')
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    reservations = db.relationship('Reservation', backref='equipment', lazy=True)

    @property
    def available_stock(self):
        """Calculate available stock by subtracting approved (not returned) reservations."""
        borrowed = db.session.query(
            db.func.coalesce(db.func.sum(Reservation.quantity), 0)
        ).filter(
            Reservation.equipment_id == self.id,
            Reservation.status == 'Disetujui'
        ).scalar()
        return max(0, self.stock - borrowed)


class Reservation(db.Model):
    __tablename__ = 'reservations'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    equipment_id = db.Column(db.Integer, db.ForeignKey('equipment.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False, default=1)
    course = db.Column(db.String(150), nullable=True)
    lecturer = db.Column(db.String(100), nullable=True)
    borrow_time = db.Column(db.DateTime, nullable=False)
    return_time = db.Column(db.DateTime, nullable=False)
    purpose = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(50), nullable=False, default='Menunggu')
    reject_reason = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=True, onupdate=datetime.utcnow)
