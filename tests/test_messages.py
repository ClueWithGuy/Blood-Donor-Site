import pytest
from datetime import date
from app.models import Donor, Message
from app.database import db

@pytest.fixture
def message_donors(app):
    with app.app_context():
        donor1 = Donor(
            school_id="TEST001",
            name="Donor One",
            date_of_birth=date(2000, 5, 15),
            gender="Male",
            batch="2022",
            department="CSE",
            email="donor1@example.com",
            password_hash="hashed_password",
            cellphone="01700000001",
            blood_group="O+",
            address="Test Address"
        )

        donor2 = Donor(
            school_id="TEST002",
            name="Donor Two",
            date_of_birth=date(2000, 6, 15),
            gender="Female",
            batch="2022",
            department="CSE",
            email="donor2@example.com",
            password_hash="hashed_password",
            cellphone="01700000002",
            blood_group="A+",
            address="Test Address"
        )

        db.session.add_all([donor1, donor2])
        db.session.commit()

        return "TEST001", "TEST002"


def test_get_messages(app, client, message_donors):
    sender, receiver = message_donors
    with client.session_transaction() as session:
        session["school_id"] = sender
    with app.app_context():
        
        message = Message(
            id= 1,
            sender_school_id= sender,
            receiver_school_id= receiver,
            message= "Yo my nigga",
            is_read= False,
            created_at= date(2026, 5, 25)
        )

        message2 = Message(
            id= 2,
	    sender_school_id= sender,
            receiver_school_id= receiver,
            message= "Yo my man",
            is_read= False,
            created_at=	date(2026, 5, 25)
	)

        db.session.add_all([message, message2])
        db.session.commit()

    response = client.get(
        "/api/messages",
        query_string={"school_id" : receiver}
    )
    messages= response.get_json()

    assert response.status_code == 200
    assert messages["messages"][0]["message"] == "Yo my nigga"
    assert messages["messages"][1]["message"] == "Yo my man"
    assert messages["unread_count"] == 0


def test_create_message(app, client, message_donors):
    sender, receiver = message_donors
    with client.session_transaction() as session:
        session["school_id"] = sender
    
    new_message = {
        "sender_school_id" : sender,
        "receiver_school_id" : receiver,
        "message" : "Yo my nigga"
    }


    response = client.post(
        "/api/messages",
        json= new_message
    )

    messages = response.get_json()

    assert response.status_code == 201
    assert messages["data"]["sender_school_id"] == sender
    assert messages["data"]["receiver_school_id"] == receiver
    assert messages["data"]["is_read"] == False


def test_create_message_rejects_missing_required_field(client, message_donors):
    sender, receiver = message_donors
    with client.session_transaction() as session:
        session["school_id"] = sender
    response = client.post(
        "/api/messages",
        json = {}
    )

    messages = response.get_json()

    assert response.status_code == 400
    assert messages["error"] == "receiver_school_id is required"


def test_create_message_rejects_self_messaging(client, message_donors):
    sender, receiver = message_donors
    with client.session_transaction() as session:
        session["school_id"] = sender
    new_message = {
        "sender_school_id" : sender,
        "receiver_school_id" : sender,
        "message" : "Yo my nigga"
    }
    response = client.post(
	"/api/messages",
        json = new_message
    )

    messages = response.get_json()

    assert response.status_code == 400
    assert messages["error"] ==	"You cannot message yourself"

def test_create_message_rejects_unknown_donor(client, message_donors):
    sender, receiver = message_donors
    with client.session_transaction() as session:
        session["school_id"] = sender
    new_message = {
        "sender_school_id" : "sender",
        "receiver_school_id" : "receiver",
        "message" : "Yo my nigga"
    }
    response = client.post(
        "/api/messages",
        json = new_message
    )

    messages = response.get_json()

    assert response.status_code == 404
    assert messages["error"] == "Receiver not found"


def test_mark_message_read(app, client, message_donors):
    sender, receiver = message_donors
    with client.session_transaction() as session:
        session["school_id"] = receiver
        
    with app.app_context():
        message = Message(
            id= 1,
            sender_school_id= sender,
            receiver_school_id= receiver,
            message= "Yo my nigga",
            is_read= False,
            created_at= date(2026, 5, 25)
        )

        message2 = Message(
            id= 2,
            sender_school_id= sender,
            receiver_school_id= receiver,
            message= "Yo my man",
            is_read= False,
            created_at= date(2026, 5, 25)
        )

        db.session.add_all([message, message2])
        db.session.commit()

    response = client.put("/api/messages/1/read")
    message = response.get_json()

    assert response.status_code == 200
    assert message["message"] == "Message marked as read"
    assert message["is_read"] == True


def test_mark_message_read_returns_404_when_missing(client, message_donors):
    sender, receiver = message_donors
    with client.session_transaction() as session:
        session["school_id"] = sender
    response = client.put("/api/messages/1/read")
    message = response.get_json()

    assert response.status_code == 404
    assert message["error"] == "Message not found"


def test_delete_conversation(app, client, message_donors):
    sender, receiver = message_donors
    with client.session_transaction() as session:
        session["school_id"] = sender
    with app.app_context():
        sender, receiver = message_donors
        message = Message(
            id= 1,
            sender_school_id= sender,
            receiver_school_id= receiver,
            message= "Yo my nigga",
            is_read= False,
            created_at= date(2026, 5, 25)
        )

        message2 = Message(
            id= 2,
            sender_school_id= receiver,
            receiver_school_id= sender,
            message= "Yo my man",
            is_read= False,
            created_at= date(2026, 5, 25)
        )

        db.session.add_all([message, message2])
        db.session.commit()

    response = client.delete("/api/messages/conversation/TEST001/TEST002")
    message = response.get_json()

    assert response.status_code == 200
    assert message["message"] == "Conversation deleted successfully"


def test_delete_conversation_returns_404_when_missing(client, message_donors):
    sender, receiver = message_donors
    with client.session_transaction() as session:
        session["school_id"] = sender
    response = client.delete("/api/messages/conversation/TEST001/TEST002")
    message = response.get_json()

    assert response.status_code == 404
    assert message["error"] == "Conversation not found"
