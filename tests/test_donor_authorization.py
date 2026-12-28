from datetime import date
from app.models import Donor

def create_test_donor():
    donor = Donor(
        school_id="TEST001",
        name="Test Donor",
        date_of_birth=date(2000, 1, 1),
        gender="Male",
        batch="2022",
        department="CSE",
        email="test@example.com",
        password_hash="test-hash",
        cellphone="0123456789",
        blood_group="A+",
        address="Test Address"
    )

    donor2 = Donor(
            school_id="TEST002",
            name="Test Donor2",
            date_of_birth=date(2000, 1, 1),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test2@example.com",
            password_hash="test-hash",
            cellphone="0123456789",
            blood_group="A+",
            address="Test Address"
	)

    from app.database import db
    db.session.add_all([donor, donor2])
    db.session.commit()

    donor = Donor.query.filter_by(school_id="TEST001").first()
    donor2 = Donor.query.filter_by(school_id="TEST002").first()

    return donor, donor2


def test_unauthenticated_user_cannot_update_donor(client):
    response = client.put(
        "/api/donors/TEST001",
        json={
            "name" : "debuda"
        }
    )

    assert response.status_code == 401
    assert response.get_json()["error"] == "Authentication required"
        

def test_owner_can_update_own_donor_profile(app, client):
    with app.app_context():
        create_test_donor()

    with client.session_transaction() as session:
        session["school_id"] = "TEST001"
    response = client.put(
        "/api/donors/TEST001",
        json={
            "name" : "debuda"

        }
    )

    assert response.status_code == 200
    assert response.get_json()["message"] == "Donor updated successfully"


def test_non_owner_cannot_update_other_donor_profile(app, client):
    with app.app_context():
        donor, donor2 = create_test_donor()
        
    with client.session_transaction() as session:
        session["school_id"] = donor2.school_id

    response = client.put(
        "/api/donors/TEST001",
        json={
            "name" : "debuda"
        }
    )

    assert response.status_code == 403
    assert response.get_json()["error"] == "You are not authorized to modify this donor"

    with app.app_context():
        test_donor = Donor.query.filter_by(school_id=donor.school_id).first()

    assert test_donor.name == "Test Donor"


def test_non_owner_cannot_update_donor_availability(app, client):
    with app.app_context():
        donor, donor2 = create_test_donor()

    with client.session_transaction() as session:
        session["school_id"] = donor.school_id

    response = client.put(
        "/api/donors/TEST002/availability",
        json={
            "is_active" : False
        }
    )

    assert response.status_code == 403
    assert response.get_json()["error"] == "You are not authorized to modify this donor"

    with app.app_context():
        test_donor = Donor.query.filter_by(school_id=donor.school_id).first()

    assert test_donor.is_active is True


def test_unauthenticated_user_cannot_update_donor_availability(client):
    response = client.put(
        "/api/donors/TEST002/availability",
        json= {
            "is_active" : False
        }
    )

    assert response.status_code == 401
    assert response.get_json()["error"] == "Authentication required"


def test_owner_can_update_availability(app, client):
    with app.app_context():
        donor, donor2 = create_test_donor()

    with client.session_transaction() as session:
        session["school_id"] = donor.school_id

    response = client.put(
        "/api/donors/TEST001/availability",
        json= {
            "is_active" : False 
        }
    )

    assert response.status_code == 200
    assert response.get_json()["message"] == "Donor availability updated successfully"
    assert response.get_json()["school_id"] == donor.school_id
    assert response.get_json()["is_active"] is False
