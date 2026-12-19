import pytest
from app.database import db
from app.models import Message
from sqlalchemy.exc import IntegrityError


def test_create_message(app):
    with app.app_context():
        new_message = Message(
            sender_school_id="Test001",
            receiver_school_id="Test002",
            message="Yo man are u there?"
        )

        db.session.add(new_message)
        db.session.commit()

        messages = Message.query.filter_by(
            sender_school_id = "Test001"
        ).first()

        assert messages is not None
        assert messages.sender_school_id == "Test001"
        assert messages.receiver_school_id == "Test002"
        assert messages.message == "Yo man are u there?"
        assert messages.is_read is False
        assert messages.created_at is not None


def test_message_requires_sender_school_id(app):
    with app.app_context():
        new_message = Message(
            receiver_school_id="Test002",
            message="Yo man are u there?"
        )

        db.session.add(new_message)

        with pytest.raises(IntegrityError):
            db.session.commit()

        db.session.rollback()


def test_message_requires_receiver_school_id(app):
    with app.app_context():
        new_message = Message(
            sender_school_id="Test002",
            message="Yo man are u there?"
        )

        db.session.add(new_message)

        with pytest.raises(IntegrityError):
            db.session.commit()

        db.session.rollback()


def test_message_requires_message(app):
    with app.app_context():
        new_message = Message(
            sender_school_id="Test001",
            receiver_school_id = "Test002"
        )

        db.session.add(new_message)

        with pytest.raises(IntegrityError):
            db.session.commit()

        db.session.rollback()
