import pytest
from app import create_app
from extensions import db
from app.models.user import Role, User
from app.models.school import School
from app.models.audit import AuditLog

@pytest.fixture
def app():
    app = create_app("testing")
    with app.app_context():
        db.create_all()
        Role.seed_roles()
        from app.services.curriculum_seeder import seed_curriculum_and_library
        seed_curriculum_and_library()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

@pytest.fixture
def runner(app):
    return app.test_cli_runner()

@pytest.fixture
def student_user(app):
    role = Role.get_by_name("student")
    user = User(
        username="learner1",
        email="learner1@vidyasetu.in",
        first_name="Ravi",
        last_name="Kumar",
        role_id=role.id,
        is_active=True
    )
    user.set_password("StudentPass@123")
    db.session.add(user)
    db.session.commit()
    return user

@pytest.fixture
def teacher_user(app):
    role = Role.get_by_name("teacher")
    user = User(
        username="teacher1",
        email="teacher1@vidyasetu.in",
        first_name="Anita",
        last_name="Sharma",
        role_id=role.id,
        is_active=True
    )
    user.set_password("TeacherPass@123")
    db.session.add(user)
    db.session.commit()
    return user

@pytest.fixture
def superadmin_user(app):
    role = Role.get_by_name("super_admin")
    user = User(
        username="superadmin",
        email="admin@vidyasetu.in",
        first_name="Super",
        last_name="Admin",
        role_id=role.id,
        is_active=True
    )
    user.set_password("AdminPass@123")
    db.session.add(user)
    db.session.commit()
    return user
