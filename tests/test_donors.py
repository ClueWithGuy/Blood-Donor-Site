from datetime import date
from app.database import db
from app.models import Donor

def test_get_all_donors(app, client):
    with app.app_context():
        donor = Donor(
            school_id="TEST001",
            name="Test Donor",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test1@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="O+",
            address="Test Address"
        )

        donor2 = Donor(
            school_id="TEST002",
            name="Test Donor2",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test2@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="O+",
            address="Test Address"
        )

        db.session.add_all([donor, donor2])
        db.session.commit()

    response = client.get("/api/donors")
    donors = response.get_json()

    assert response.status_code == 200
    assert donors[0]["school_id"] == "TEST001"
    assert donors[1]["school_id"] == "TEST002"



def test_get_donor_by_school_id(app, client):
    with app.app_context():
        donor = Donor(
            school_id="TEST001",
            name="Test Donor",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test1@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="O+",
            address="Test Address"
        )

        donor2 = Donor(
            school_id="TEST002",
            name="Test Donor2",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test2@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="O+",
            address="Test Address"
        )

        db.session.add_all([donor, donor2])
        db.session.commit()

        response1 = client.get(
            "/api/donors/TEST001",
        )

        assert response1.status_code == 200
        assert response1.get_json()["school_id"] == "TEST001"


def test_get_donor_returns_404_when_missing(client):
    response1 = client.get(
            "/api/donors/TEST001",
    )

    assert response1.status_code == 404
    assert response1.get_json()["error"] == "donor not found"


def test_get_donors_by_blood_group(app, client):
    with app.app_context():
        donor = Donor(
            school_id="TEST001",
            name="Test Donor",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test1@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="B+",
            address="Test Address"
        )

        donor2 = Donor(
            school_id="TEST002",
            name="Test Donor2",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test2@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="A+",
            address="Test Address"
        )

        db.session.add_all([donor, donor2])
        db.session.commit()

    response = client.get(
        "/api/donors",
        query_string={"blood_group" : "A+"}
    )

    assert response.status_code == 200
    assert response.get_json()[0]["school_id"] == "TEST002"
    assert len(response.get_json()) == 1


def test_get_donors_by_department(app, client):
    with app.app_context():
        donor = Donor(
            school_id="TEST001",
            name="Test Donor",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test1@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="B+",
            address="Test Address"
        )

        donor2 = Donor(
            school_id="TEST002",
            name="Test Donor2",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="EEE",
            email="test2@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="A+",
            address="Test Address"
        )

        db.session.add_all([donor, donor2])
        db.session.commit()

    response = client.get(
        "/api/donors",
        query_string={"department" : "EEE"}
    )

    assert response.status_code == 200
    assert response.get_json()[0]["school_id"] == "TEST002"
    assert len(response.get_json()) == 1


def test_get_donors_by_availability(app, client):
    with app.app_context():
        donor = Donor(
            school_id="TEST001",
            name="Test Donor",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test1@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="B+",
            address="Test Address",
            is_active = False
        )

        donor2 = Donor(
            school_id="TEST002",
            name="Test Donor2",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="EEE",
            email="test2@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="A+",
            address="Test Address"
        )

        db.session.add_all([donor, donor2])
        db.session.commit()

    true_response = client.get(
        "/api/donors",
        query_string={"is_active" : "True"}
    )

    assert true_response.status_code == 200
    assert true_response.get_json()[0]["school_id"] == "TEST002"
    assert len(true_response.get_json()) == 1

    false_response = client.get(
        "/api/donors",
        query_string={"is_active" : "False"}
    )

    assert false_response.status_code == 200
    assert false_response.get_json()[0]["school_id"] == "TEST001"
    assert len(false_response.get_json()) == 1


def test_update_donor_profile(app, client):
    with app.app_context():
        donor = Donor(
            school_id="TEST001",
            name="Test Donor",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test1@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="O+",
            address="Test Address"
        )

        db.session.add(donor)
        db.session.commit()

    #Updating non-existant donor
    response = client.put(
        "/api/donors/TEST002",
        json={
            "name" : "Bodda"
        }
    )

    assert response.status_code == 404
    assert response.get_json()["error"] == "Donor not found"

    #Checking if donor is updated
    response2 = client.put(
        "/api/donors/TEST001",
        json={
            "name" : "Bodda"
        }
    )

    assert response2.status_code == 200
    assert response2.get_json()["message"] == "Donor updated successfully"
    assert response2.get_json()["school_id"] == "TEST001"

    with app.app_context():
        updated_donor = Donor.query.filter_by(school_id="TEST001").first()
        assert updated_donor.name == "Bodda"


def test_update_donor_availability(app, client):
    with app.app_context():
        donor = Donor(
            school_id="TEST001",
            name="Test Donor",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test1@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="O+",
            address="Test Address"
        )

        db.session.add(donor)
        db.session.commit()

        test_donor = Donor.query.filter_by(school_id="TEST001").first()
        assert test_donor.is_active is True

    #Updating non-existant donor                                                                                                                                                     
    response = client.put(
        "/api/donors/TEST002/availability",
        json={
            "is_active" : False
        }
    )
    assert response.status_code == 404
    assert response.get_json()["error"] == "Donor not found"

    #Checking if donor is updated
    response2 = client.put(
        "/api/donors/TEST001/availability",
        json={
            "is_active" : False
        }
    )
    assert response2.get_json()["message"] == "Donor availability updated successfully"
    assert response2.get_json()["school_id"] == "TEST001"
    assert response2.get_json()["is_active"] == False

    #Request without active status
    response3 = client.put(
        "/api/donors/TEST001/availability",
        json={}
    )
    assert response3.status_code == 400
    assert response3.get_json()["error"] == "is_active is required"


def test_dev_delete_donor(app, client):
    with app.app_context():
        donor = Donor(
            school_id="TEST001",
            name="Test Donor",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test1@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="O+",
            address="Test Address"
        )

        donor2 = Donor(
            school_id="TEST002",
            name="Test Donor2",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test2@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="O+",
            address="Test Address"
        )

        db.session.add_all([donor, donor2])
        db.session.commit()
        count = Donor.query.count()
        assert count == 2

    response = client.delete("/api/dev/delete-donor/TEST003")

    assert response.status_code == 404
    assert response.get_json()["error"] == "Donor not found"

    response2 = client.delete("/api/dev/delete-donor/TEST001")
    
    assert response2.status_code == 200
    assert response2.get_json()["message"] == "Donor deleted successfully"
