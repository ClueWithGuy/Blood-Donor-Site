import pytest
from app.database import db
from app.models import Donation
from sqlalchemy.exc import IntegrityError



def test_create_donation(app):
    with app.app_context():
        donation = Donation(
            donor_school_id="Test001",
            request_id=1,
            notes="You accepted a blood donation request"
        )

        db.session.add(donation)
        db.session.commit()

        log = Donation.query.first()

        assert log is not None
        assert log.donor_school_id == "Test001"
        assert log.request_id == 1
        assert log.notes == "You accepted a blood donation request"
        assert log.donation_date is not None


def test_donation_requires_request_id(app):
    with app.app_context():
        donation = Donation(
            donor_school_id="Test001",
            notes="You accepted a blood donation request"
        )

        db.session.add(donation)
        with pytest.raises(IntegrityError):
            db.session.commit()

        db.session.rollback()


def test_donation_requires_donor_school_id(app):
    with app.app_context():
        donation = Donation(
            request_id=1,
            notes="You accepted a blood donation request"
        )

        db.session.add(donation)
        with pytest.raises(IntegrityError):
            db.session.commit()

        db.session.rollback()


def test_donation_notes_are_optional(app):
    with app.app_context():
        donation = Donation(
            donor_school_id="Test001",
            request_id=1,
        )

        db.session.add(donation)
        db.session.commit()

        log = Donation.query.first()

        assert log is not None
        assert log.notes is None
