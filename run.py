"""
VidyaSetu – Application entry point.

Development:
    python run.py

Production (use Gunicorn instead):
    gunicorn "run:app" --bind 0.0.0.0:5000 --workers 4
"""
import os
from app import create_app

env = os.environ.get("FLASK_ENV", "development")
app = create_app(env)


@app.cli.command("seed-db")
def seed_db():
    """Seed the database with default roles and an initial super admin."""
    from extensions import db
    from app.models.user import Role, User

    db.create_all()
    Role.seed_roles()
    print("✓ Roles seeded.")

    # Create default super admin if none exists
    super_role = Role.get_by_name("super_admin")
    existing = User.query.filter_by(role_id=super_role.id).first() if super_role else None
    if not existing and super_role:
        admin = User(
            username="superadmin",
            email="admin@vidyasetu.in",
            first_name="Super",
            last_name="Admin",
            role_id=super_role.id,
            is_active=True,
            email_verified=True,
            preferred_language="en",
        )
        admin.set_password("Admin@1234")
        db.session.add(admin)
        db.session.commit()
        print("✓ Default super admin created.")
        print("  Username : superadmin")
        print("  Password : Admin@1234")
        print("  ⚠ CHANGE THIS PASSWORD IMMEDIATELY AFTER FIRST LOGIN.")
    else:
        print("✓ Super admin already exists.")


@app.cli.command("create-db")
def create_db():
    """Create all database tables (use Flask-Migrate in production)."""
    from extensions import db
    db.create_all()
    print("✓ Database tables created.")


if __name__ == "__main__":
    host = os.environ.get("APP_HOST", "0.0.0.0")
    port = int(os.environ.get("APP_PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "1") == "1"
    app.run(host=host, port=port, debug=debug)
