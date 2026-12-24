from datetime import datetime, date
from app.models import BloodRequest
from app.database import db

def test_get_open_requests(app, client):
    with app.app_context():
        request = BloodRequest(
            id = 1,
            patient_name = "Debuda",
            blood_group = "A+",
            hospital = "Epic Hospital",
            gender = "Male",
            contact = "01720202020",
            urgency = "urgent",
            status =  "open",
            created_at = date(2026, 5, 25)
        )

        request2 = BloodRequest(
            id= 2,
            patient_name="Roktima",
            blood_group= "B+",
            hospital="Epic Hospital",
            gender="Male",
            contact="017232082424",
            urgency="urgent",
            status= "open",
            created_at= date(2026, 5, 25)
	)

        db.session.add_all([request, request2])
        db.session.commit()

        count = BloodRequest.query.count()
        assert count == 2

    response = client.get("/api/requests")
    requests = response.get_json()
    
    assert response.status_code == 200
    assert requests[0]["patient_name"] == "Debuda"
    assert requests[1]["patient_name"] == "Roktima"


def test_get_requests_excludes_closed_requests(app, client):
    with app.app_context():
        request = BloodRequest(
            id = 1,
            patient_name = "Debuda",
            blood_group = "A+",
            hospital = "Epic Hospital",
            gender = "Male",
            contact = "01720202020",
            urgency = "urgent",
            status =  "open",
            created_at = date(2026, 5, 25)
        )

        request2 = BloodRequest(
            id= 2,
            patient_name="Roktima",
            blood_group= "B+",
            hospital="Epic Hospital",
            gender="Male",
            contact="017232082424",
            urgency="urgent",
            status= "closed",
            created_at= date(2026, 5, 25)
        )

        db.session.add_all([request, request2])
        db.session.commit()
        
        count = BloodRequest.query.count()
        assert count == 2

    response = client.get("/api/requests")
    requests = response.get_json()

    assert response.status_code == 200
    assert len(requests) == 1
    assert requests[0]["patient_name"] == "Debuda"


def test_get_requests_returns_empty_list_when_none_exist(client):
    response = client.get("/api/requests")
    requests = response.get_json()

    assert response.status_code == 200
    assert requests == []


def test_create_blood_request(client):
    blood_request = {
        "patient_name" : "Roki",
        "blood_group" : "A+",
        "hospital" : "Epic Hospital",
        "gender" : "Female",
        "contact" : "01903892039",
        "urgency" : "urgent",
        "status" : "open"
    }

    response = client.post(
        "/api/requests",
        json= blood_request
    )

    assert response.status_code == 201
    assert response.get_json()["message"] == "Blood request created successfully"
    assert response.get_json()["request"]["patient_name"]  == "Roki"


def test_create_blood_request_uses_default_urgency(client):
    blood_request = {
        "patient_name" : "Roki",
        "blood_group" : "A+",
        "hospital" : "Epic Hospital",
        "gender" : "Female",
        "contact" : "01903892039",
    }

    response = client.post(
        "/api/requests",
        json= blood_request
    )
    request = response.get_json()

    assert response.status_code == 201
    assert request["message"] == "Blood request created successfully"
    assert request["request"]["patient_name"]  == "Roki"
    assert request["request"]["urgency"] == "normal"


def test_create_blood_request_rejects_missing_required_field(client):
    blood_request = {
	"blood_group" : "A+",
	"hospital" : "Epic Hospital",
	"gender" : "Female",
	"contact" : "01903892039",
    }

    response = client.post(
	"/api/requests",
	json= blood_request
    )
    request = response.get_json()

    assert response.status_code == 400
    assert request["error"] == "patient_name is required"


def test_create_blood_request_rejects_empty_json(client):
    response = client.post(
	"/api/requests",
	json= {}
    )
    request = response.get_json()

    assert response.status_code == 400
    assert request["error"] == "patient_name is required"
    
