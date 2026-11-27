from app.models.user import User, Role
from app.models.school import School, SchoolAssignment
from app.models.audit import AuditLog
from extensions import db

def test_password_hashing():
    u = User(username="testuser", email="test@vidyasetu.in", first_name="Test", last_name="User", role_id=1)
    u.set_password("SecurePass@123")
    assert u.password_hash != "SecurePass@123"
    assert u.check_password("SecurePass@123") is True
    assert u.check_password("WrongPass@123") is False

def test_role_hierarchy(app):
    student_role = Role.get_by_name("student")
    teacher_role = Role.get_by_name("teacher")
    admin_role = Role.get_by_name("school_admin")
    super_role = Role.get_by_name("super_admin")

    assert student_role is not None
    assert student_role.is_staff is False
    assert teacher_role.is_staff is True
    assert admin_role.is_staff is True
    assert super_role.is_staff is True

def test_user_roles_and_locking(app, student_user):
    assert student_user.is_student is True
    assert student_user.is_staff is False
    assert student_user.is_locked is False

    student_user.record_failed_login(max_attempts=3, lockout_minutes=15)
    student_user.record_failed_login(max_attempts=3, lockout_minutes=15)
    assert student_user.is_locked is False
    student_user.record_failed_login(max_attempts=3, lockout_minutes=15)
    assert student_user.is_locked is True

    student_user.reset_failed_logins()
    assert student_user.is_locked is False

def test_audit_logging(app, student_user):
    entry = AuditLog.log(
        action="TEST_ACTION",
        user_id=student_user.id,
        entity_type="User",
        entity_id=student_user.id,
        ip_address="127.0.0.1"
    )
    db.session.commit()
    assert entry.id is not None
    fetched = AuditLog.query.filter_by(action="TEST_ACTION").first()
    assert fetched.user_id == student_user.id
