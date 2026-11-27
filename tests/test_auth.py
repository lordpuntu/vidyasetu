from flask import url_for
from app.models.user import User

def test_public_pages(client):
    routes = ["/", "/about", "/features", "/contact", "/privacy", "/terms"]
    for r in routes:
        res = client.get(r)
        assert res.status_code == 200
        assert b"VidyaSetu" in res.data

def test_student_registration(client, app):
    res = client.post("/auth/register", data={
        "first_name": "Suresh",
        "last_name": "Rao",
        "username": "sureshrao",
        "email": "suresh@vidyasetu.in",
        "class_id": "10",
        "stream": "na",
        "preferred_language": "kn",
        "password": "Password@123",
        "confirm_password": "Password@123",
        "agree_terms": "y"
    }, follow_redirects=True)
    assert res.status_code == 200
    with app.app_context():
        user = User.query.filter_by(username="sureshrao").first()
        assert user is not None
        assert user.preferred_language == "kn"
        assert user.check_password("Password@123") is True
        assert user.is_student is True

def test_login_and_logout(client, student_user):
    # Test invalid login
    res = client.post("/auth/login", data={
        "login": "learner1",
        "password": "WrongPassword@123"
    }, follow_redirects=True)
    assert b"Incorrect password" in res.data or b"Invalid username" in res.data

    # Test valid login
    res = client.post("/auth/login", data={
        "login": "learner1",
        "password": "StudentPass@123"
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"learner1" in res.data or b"Ravi" in res.data
    assert b"Dashboard" in res.data

    # Test logout
    res = client.get("/auth/logout", follow_redirects=True)
    assert res.status_code == 200
    assert b"signed out" in res.data

def test_role_access_control(client, student_user, teacher_user):
    # Unauthenticated access to student dashboard
    res = client.get("/student/dashboard")
    assert res.status_code == 302
    assert "/auth/login" in res.headers["Location"]

    # Student accessing staff dashboard should be 403 Forbidden
    client.post("/auth/login", data={"login": "learner1", "password": "StudentPass@123"}, follow_redirects=True)
    res = client.get("/staff/dashboard")
    assert res.status_code == 403
    assert b"Access Denied" in res.data
    client.get("/auth/logout")

    # Teacher accessing staff dashboard
    client.post("/auth/login", data={"login": "teacher1", "password": "TeacherPass@123"}, follow_redirects=True)
    res = client.get("/staff/dashboard")
    assert res.status_code == 200
    assert b"Staff Dashboard" in res.data

    # Teacher accessing superadmin-only users list
    res = client.get("/staff/users")
    assert res.status_code == 403
    client.get("/auth/logout")
