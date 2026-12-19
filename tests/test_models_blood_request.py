import pytest
from app.database import db
from app.models import BloodRequest
from sqlalchemy.exc import IntegrityError

def test_create_blood_request(app):
    with app.app_context():
        blood_request = BloodRequest(
            patient_name="John Doe",
            blood_group="O+",
            hospital="City Hospital",
            gender="Male",
            contact="01700000000"
        )

        db.session.add(blood_request)
        db.session.commit()

        saved_request = BloodRequest.query.first()

        assert saved_request is not None
        assert saved_request.patient_name == "John Doe"
        assert saved_request.blood_group == "O+"
        assert saved_request.urgency == "normal"
        assert saved_request.status == "open"


def test_blood_request_requires_patient_name(app):
    with app.app_context():
        blood_request = BloodRequest(
            blood_group="O+",
            hospital="City Hospital",
            gender="Male",
            contact="01700000000"
        )

        db.session.add(blood_request)

        with pytest.raises(IntegrityError):
            db.session.commit()

        db.session.rollback()
