from app import create_app
from app.extensions import db
from app.models import User, Category
import os

app = create_app()


@app.cli.command("init-db")
def init_db():
    """Create all database tables and seed default data."""
    db.create_all()
    print("Database tables created.")

    # Seed default categories
    default_categories = [
        {"name": "Proyektor", "description": "Perangkat proyektor untuk presentasi"},
        {"name": "Kabel", "description": "Kabel HDMI, VGA, dan kabel ekstensi"},
        {"name": "Audio", "description": "Speaker dan mikrofon"},
        {"name": "Adapter", "description": "Adapter dan konverter"},
        {"name": "Lainnya", "description": "Peralatan multimedia lainnya"},
    ]

    for cat_data in default_categories:
        if not Category.query.filter_by(name=cat_data["name"]).first():
            category = Category(**cat_data)
            db.session.add(category)

    db.session.commit()
    print("Default categories seeded.")


@app.cli.command("create-admin")
def create_admin():
    """Create a default admin user."""
    email = "admin@unibale.ac.id"
    if User.query.filter_by(email=email).first():
        print(f"Admin with email {email} already exists.")
        return

    admin = User(
        identifier="ADMIN-001",
        full_name="System Administrator",
        email=email,
        user_type="Admin",
        phone_number="081234567890",
    )
    admin.set_password("admin123")
    db.session.add(admin)
    db.session.commit()
    print(f"Admin user created: {email} / admin123")


if __name__ == "__main__":
    app.run(debug=True)
