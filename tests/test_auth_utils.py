from datetime import date

from flask import g, session

from app.auth.utils import get_current_user, login_required, is_owner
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

    from app.database import db
    db.session.add(donor)
    db.session.commit()

    return donor


def test_get_current_user_without_session(app):
    with app.test_request_context():
        assert get_current_user() is None


def test_get_current_user_with_valid_session(app):
    with app.test_request_context():
        donor = create_test_donor()
        session["school_id"] = donor.school_id

        assert get_current_user() == donor


def test_get_current_user_with_invalid_session(app):
    with app.test_request_context():
        session["school_id"] = "TEST002"
        
        assert session["school_id"] == "TEST002"
        assert get_current_user() is None


def test_login_required_without_authentication(app):
    with app.test_request_context():
        @login_required
        def protected():
            return "protected"

        response, status_code = protected()

        assert status_code == 401
        assert response.get_json()["error"] == "Authentication required"


def test_login_required_with_authentication(app):
    with app.test_request_context():
        donor = create_test_donor()
        session["school_id"] = donor.school_id
        @login_required
        def protected():
            return "protected"

        response = protected()
        
        assert response == "protected"
        assert g.current_user == donor


def test_is_owner(app):
    with app.test_request_context():
        donor = create_test_donor()
        session["school_id"] = donor.school_id
        @login_required
        def protected():
            assert is_owner("TEST001") is True
            assert is_owner("TEST002") is False

        protected()
        
