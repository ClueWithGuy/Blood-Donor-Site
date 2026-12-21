from datetime import date
from werkzeug.security import generate_password_hash
from app.database import db
from app.models import Donor

def test_register_creates_donor(app, client):

    response = client.post(
        "/api/register",
        json={
            "school_id" : "Test001",
            "name" : "Test Donor",
            "date_of_birth" : "2000-01-01",
            "gender" : "male",
            "batch" : "47",
            "department" : "CSE",
            "email" : "test@example.com",
            "password" : "testpass123",
            "cellphone" : "01700000000",
            "blood_group" : "O+",
            "address" : "Dhaka"
        }
    )

    assert response.status_code == 201
    assert response.get_json()["message"] == "Donor Registered Successfully"
    
    with app.app_context():
        saved_donor = Donor.query.filter_by(school_id="Test001").first()

    assert saved_donor is not None
        

def test_register_rejects_missing_school_id(app, client):    
    response = client.post(
        "/api/register",
        json={
            "name" : "Test Donor",
            "date_of_birth" : "2000-01-01",
            "gender" : "male",
            "batch" : "47",
            "department" : "CSE",
            "email" : "test@example.com",
            "password" : "testpass123",
            "cellphone" : "01700000000",
            "blood_group" : "O+",
            "address" : "Dhaka"
        }
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "school_id is required"

    with app.app_context():
        saved_donor = Donor.query.filter_by(school_id="Test001").first()

    assert saved_donor is None


def test_register_rejects_duplicate_school_id(app, client):
    client.post(
        "/api/register",
        json={
            "school_id" : "Test001",
            "name" : "Test Donor",
            "date_of_birth" : "2000-01-01",
            "gender" : "male",
            "batch" : "47",
            "department" : "CSE",
            "email" : "test@example.com",
            "password" : "testpass123",
            "cellphone" : "01700000000",
            "blood_group" : "O+",
            "address" : "Dhaka"
        }
    )
    
    response = client.post(
        "/api/register",
        json={
            "school_id" : "Test001",
            "name" : "Test Donor",
            "date_of_birth" : "2000-01-01",
            "gender" : "male",
            "batch" : "47",
            "department" : "CSE",
            "email" : "test2@example.com",
            "password" : "testpass123",
            "cellphone" : "01700000000",
            "blood_group" : "O+",
            "address" : "Dhaka"
        }
    )

    assert response.status_code == 409
    assert response.get_json()["error"] == "School ID or email is already registered"

    with app.app_context():
        count = Donor.query.filter_by(school_id="Test001").count()

    assert count == 1


def test_register_rejects_duplicate_email(app, client):
    response = client.post(
        "/api/register",
        json={
            "school_id" : "Test001",
            "name" : "Test Donor",
            "date_of_birth" : "2000-01-01",
            "gender" : "male",
            "batch" : "47",
            "department" : "CSE",
            "email" : "test@example.com",
            "password" : "testpass123",
            "cellphone" : "01700000000",
            "blood_group" : "O+",
            "address" : "Dhaka"
        }
    )

    response = client.post(
        "/api/register",
        json={
            "school_id" : "Test002",
            "name" : "Test Donor",
            "date_of_birth" : "2000-01-01",
            "gender" : "male",
            "batch" : "47",
            "department" : "CSE",
            "email" : "test@example.com",
            "password" : "testpass123",
            "cellphone" : "01700000000",
            "blood_group" : "O+",
            "address" : "Dhaka"
        }
    )

    assert response.status_code == 409
    assert response.get_json()["error"] == "School ID or email is already registered"

    with app.app_context():
        count = Donor.query.filter_by(school_id="Test001").count()

    assert count == 1


def test_register_rejects_invalid_date_format(app, client):
    response = client.post(
        "/api/register",
        json={
            "school_id" : "Test002",
            "name" : "Test Donor",
            "date_of_birth": "01-01-2000",
            "gender" : "male",
            "batch" : "47",
            "department" : "CSE",
            "email" : "test@example.com",
            "password" : "testpass123",
            "cellphone" : "01700000000",
            "blood_group" : "O+",
            "address" : "Dhaka"
        }
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "date_of_birth must be in YYYY-MM-DD format"

    with app.app_context():
        saved_donor = Donor.query.filter_by(school_id="Test001").first()

    assert saved_donor is None


def test_register_rejects_underage_donor(app, client):
    response = client.post(
        "/api/register",
        json={
            "school_id" : "Test001",
            "name" : "Test Donor",
            "date_of_birth" : "2009-01-01",
            "gender" : "male",
            "batch" : "47",
            "department" : "CSE",
            "email" : "test@example.com",
            "password" : "testpass123",
            "cellphone" : "01700000000",
            "blood_group" : "O+",
            "address" : "Dhaka"
        }
    )

    assert response.status_code == 400
    assert response.get_json()["error"] == "You must be at least 18 years old to register"

    with app.app_context():
        saved_donor = Donor.query.filter_by(school_id="Test001").first()

    assert saved_donor is None

    
    
def test_login_creates_session(app, client):
    with app.app_context():
        donor = Donor(
            school_id = "Test001",
            name = "Test Donor",
            date_of_birth = date(2000, 1, 1),
            gender = "male",
            batch = "47",
            department = "CSE",
            email = "test@example.com",
            password_hash = generate_password_hash("testpass123"),
            cellphone = "01700000000",
            blood_group = "O+",
            address = "Dhaka"
        )

        db.session.add(donor)
        db.session.commit()

    response = client.post(
        "/api/login",
        json={
            "school_id" : "Test001",
            "password" : "testpass123"
        }
    )

    with client.session_transaction() as session:
        assert session["school_id"] == "Test001"
        assert response.status_code == 200


def test_login_rejects_invalid_password(app, client):
    with app.app_context():
        donor = Donor(
            school_id = "Test001",
            name = "Test Donor",
            date_of_birth = date(2000, 1, 1),
            gender = "male",
            batch = "47",
            department = "CSE",
            email = "test@example.com",
            password_hash = generate_password_hash("testpass123"),
            cellphone = "01700000000",
            blood_group = "O+",
            address = "Dhaka"
        )

        db.session.add(donor)
        db.session.commit()

    response = client.post(
        "/api/login",
        json={
            "school_id" : "Test001",
            "password" : "wrongpass123"
        }
    )

    with client.session_transaction() as session:
        assert "school_id" not in session
        
    assert response.get_json()["error"] == "Invalid school ID or password"
    assert response.status_code == 401


def test_logout_clears_session(app, client):
    with app.app_context():
        donor = Donor(
            school_id = "Test001",
            name = "Test Donor",
            date_of_birth = date(2000, 1, 1),
            gender = "male",
            batch = "47",
            department = "CSE",
            email = "test@example.com",
            password_hash = generate_password_hash("testpass123"),
            cellphone = "01700000000",
            blood_group = "O+",
            address = "Dhaka"
        )

        db.session.add(donor)
        db.session.commit()

    login_response = client.post(
        "/api/login",
        json={
            "school_id" : "Test001",
            "password" : "testpass123"
        }
    )

    assert login_response.status_code == 200

    response = client.post(
        "/api/logout"
    )

    assert response.status_code == 200
    assert response.get_json()["message"] == "Logout Successful"

    with client.session_transaction() as session:
        assert "school_id" not in session
    


def test_dashboard_rejects_unauthenticated_user(app, client):
    response = client.post(
        "/api/register",
        json={
            "school_id" : "Test002",
            "name" : "Test Donor",
            "date_of_birth" : "2000-01-01",
            "gender" : "male",
            "batch" : "47",
            "department" : "CSE",
            "email" : "test@example.com",
            "password" : "testpass123",
            "cellphone" : "01700000000",
            "blood_group" : "O+",
            "address" : "Dhaka"
        }
    )
    assert response.status_code == 201

    dashboard_response = client.get(
        "/api/dashboard/Test002"
    )
    assert dashboard_response.status_code == 401

    login_response = client.post(
        "/api/login",
        json={
            "school_id" : "Test002",
            "password" : "testpass123"
        }
    )
    assert login_response.status_code == 200

    dashboard_response2 = client.get(
        "/api/dashboard/Test002"
    )
    assert dashboard_response2.status_code == 200



def test_dashboard_rejects_access_to_another_donor(app, client):
    response = client.post(
        "/api/register",
        json={
            "school_id" : "Test001",
            "name" : "Test Donor",
            "date_of_birth" : "2000-01-01",
            "gender" : "male",
            "batch" : "47",
            "department" : "CSE",
            "email" : "test1@example.com",
            "password" : "testpass123",
            "cellphone" : "01700000000",
            "blood_group" : "O+",
            "address" : "Dhaka"
        }
    )
    response = client.post(
        "/api/register",
        json={
            "school_id" : "Test002",
            "name" : "Test Donor",
            "date_of_birth" : "2000-01-01",
            "gender" : "male",
            "batch" : "47",
            "department" : "CSE",
            "email" : "test2@example.com",
            "password" : "testpass123",
            "cellphone" : "01700000000",
            "blood_group" : "O+",
            "address" : "Dhaka"
        }
    )

    login_response = client.post(
        "/api/login",
        json={
            "school_id" : "Test002",
            "password" : "testpass123"
        }
    )
    assert login_response.status_code == 200

    dashboard_response2 = client.get(
        "/api/dashboard/Test001"
    )
    assert dashboard_response2.status_code == 403
