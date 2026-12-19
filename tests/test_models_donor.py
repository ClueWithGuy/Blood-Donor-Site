import pytest
from sqlalchemy.exc import IntegrityError
from datetime import date
from app.database import db
from app.models import Donor

def test_create_donor(app):
    with app.app_context():
        donor = Donor(
            school_id="TEST001",
            name="Test Donor",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="O+",
            address="Test Address"
        )

        db.session.add(donor)
        db.session.commit()

        saved_donor = Donor.query.filter_by(
            school_id="TEST001"
        ).first()

        assert saved_donor is not None
        assert saved_donor.name == "Test Donor"
        assert saved_donor.email == "test@example.com"


def test_donor_requires_name(app):
    with app.app_context():
        donor = Donor(
            school_id="TEST002",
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

        db.session.add(donor)

        with pytest.raises(IntegrityError):
            db.session.commit()

        db.session.rollback()


def test_donor_school_id_must_be_unique(app):
    with app.app_context():
        donor = Donor(
            school_id="TEST001",
            name="Test Donor",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test3@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="O+",
            address="Test Address"
        )

        duplicate_donor = Donor(
            school_id="TEST001",
            name="Test Donor",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test4@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="O+",
            address="Test Address"
	)

        db.session.add(donor)
        db.session.commit()
        db.session.add(duplicate_donor)

        with pytest.raises(IntegrityError):
            db.session.commit()

        db.session.rollback()
        

def test_donor_email_must_be_unique(app):
    with app.app_context():
        donor = Donor(
            school_id="TEST001",
            name="Test Donor",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test3@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="O+",
            address="Test Address"
        )

        duplicate_donor = Donor(
            school_id="TEST002",
            name="Test Donor",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test3@example.com",
            password_hash="hashed_password",
            cellphone="01700000000",
            blood_group="O+",
            address="Test Address"
        )

        db.session.add(donor)
        db.session.commit()
        db.session.add(duplicate_donor)

        with pytest.raises(IntegrityError):
            db.session.commit()

        db.session.rollback()
