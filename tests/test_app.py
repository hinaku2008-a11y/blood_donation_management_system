from app.models import User, BloodRequest
from app.extensions import db

def register(client, email, role):
    return client.post("/register", data={
        "name": "Test Person", "email": email, "password": "password123",
        "role": role, "city": "Jaipur", "blood_group": "O+",
    }, follow_redirects=True)

def test_registration_and_login(client):
    response = register(client, "donor@example.com", "donor")
    assert b"Account created" in response.data
    response = client.post("/login", data={"email":"donor@example.com","password":"password123"}, follow_redirects=True)
    assert b"Welcome" in response.data

def test_role_protection(client):
    register(client, "recipient@example.com", "recipient")
    response = client.get("/donor/dashboard", follow_redirects=True)
    assert b"Donor access required" in response.data

def test_request_creation(client, app):
    register(client, "recipient2@example.com", "recipient")
    client.post("/login", data={"email":"recipient2@example.com","password":"password123"})
    response = client.post("/recipient/request/new", data={
        "blood_group":"O+", "units":"2", "city":"Jaipur",
        "hospital":"City Hospital", "urgency":"Urgent"
    }, follow_redirects=True)
    assert b"Blood request submitted" in response.data
    with app.app_context():
        assert BloodRequest.query.count() == 1

def test_admin_request_status(client, app):
    register(client, "rec3@example.com", "recipient")
    client.post("/login", data={"email":"rec3@example.com","password":"password123"})
    client.post("/recipient/request/new", data={"blood_group":"A+","units":"1","city":"Jaipur","hospital":"Hospital"})
    client.get("/logout")
    with app.app_context():
        admin = User(name="Admin", email="admin@example.com", role="admin")
        admin.set_password("password123")
        db.session.add(admin)
        db.session.commit()
    client.post("/login", data={"email":"admin@example.com","password":"password123"})
    response = client.post("/admin/requests/1/status", data={"status":"In Progress"}, follow_redirects=True)
    assert b"Request status updated" in response.data
    with app.app_context():
        assert BloodRequest.query.first().status == "In Progress"
