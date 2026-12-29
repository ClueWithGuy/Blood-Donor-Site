from app.models import Message, Donor
from app.database import db
from datetime import date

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

    hacker = Donor(
            school_id="TEST003",
            name="HACKER",
            date_of_birth=date(2000, 1, 1),
            gender="Male",
            batch="2022",
            department="CSE",
            email="test3@example.com",
            password_hash="test-hash",
            cellphone="0123456789",
            blood_group="A+",
            address="Test Address"
        )

    from app.database import db
    db.session.add_all([donor, donor2, hacker])
    db.session.commit()

    donor = Donor.query.filter_by(school_id="TEST001").first()
    donor2 = Donor.query.filter_by(school_id="TEST002").first()
    hacker = Donor.query.filter_by(school_id="TEST003").first()

    return donor, donor2, hacker


def test_unauthenticated_user_cannot_get_messages(app,client):
    with app.app_context():
        sender, receiver, hacker = create_test_donor()
        message = Message(
            id= 1,
            sender_school_id= sender.school_id,
            receiver_school_id= receiver.school_id,
            message= "Yo my nigga",
            is_read= False,
            created_at= date(2026, 5, 25)
        )
        db.session.add(message)
        db.session.commit()

    response = client.get(
        "/api/messages"
    )
    messages= response.get_json()

    assert response.status_code == 401
    assert messages["error"] == "Authentication required"

        
def test_authenticated_user_can_get_own_messages(app, client):
    with app.app_context():
        sender, receiver, hacker = create_test_donor()
        message = Message(
            id= 1,
            sender_school_id= sender.school_id,
            receiver_school_id= receiver.school_id,
            message= "Yo my nigga",
            is_read= False,
            created_at= date(2026, 5, 25)
        )
        sender_id = sender.school_id
        receiver_id = receiver.school_id
        db.session.add(message)
        db.session.commit()

    with client.session_transaction() as session:
        session["school_id"] = sender_id

    response = client.get(
        "/api/messages"
    )
    messages= response.get_json()

    assert response.status_code == 200
    assert messages["messages"][0]["message"] == "Yo my nigga"


def test_user_cannot_get_another_users_conversation(app, client):
    with app.app_context():
        sender, receiver, hacker = create_test_donor()
        message = Message(
            id= 1,
            sender_school_id= sender.school_id,
            receiver_school_id= receiver.school_id,
            message= "Yo my nigga",
            is_read= False,
            created_at= date(2026, 5, 25)
        )
        sender_id = sender.school_id
        receiver_id = receiver.school_id
        hacker_id = hacker.school_id
        db.session.add(message)
        db.session.commit()

    with client.session_transaction() as session:
        session["school_id"] = hacker_id

    response = client.get(
        "/api/messages"
    )
    messages= response.get_json()

    assert response.status_code == 200
    assert messages["messages"] == []


def test_unauthenticated_user_cannot_create_message(app, client):
    with app.app_context():
        sender, receiver, hacker = create_test_donor()
        message = Message(
            id= 1,
            sender_school_id= sender.school_id,
            receiver_school_id= receiver.school_id,
            message= "Yo my nigga",
            is_read= False,
            created_at= date(2026, 5, 25)
        )
        sender_id = sender.school_id
        receiver_id = receiver.school_id
        hacker_id = hacker.school_id
        db.session.add(message)
        db.session.commit()

    response = client.post(
        "/api/messages"
    )
    messages= response.get_json()

    assert response.status_code == 401
    assert messages["error"] == "Authentication required"


def test_authenticated_user_can_create_message(app, client):
    with app.app_context():
        sender, receiver, hacker = create_test_donor()

        sender_id = sender.school_id
        receiver_id = receiver.school_id
        hacker_id = hacker.school_id

    with client.session_transaction() as session:
        session["school_id"] = sender_id

    response = client.post(
        "/api/messages",
        json={
            "receiver_school_id" : receiver_id,
            "message" : "Yo my nigga"
        }
    )
    messages= response.get_json()

    assert response.status_code == 201
    assert messages["message"] == "Message sent successfully"
    assert messages["data"]["sender_school_id"] == sender_id
    assert messages["data"]["receiver_school_id"] == receiver_id


def test_user_cannot_impersonate_another_sender(app, client):
    with app.app_context():
        sender, receiver, hacker = create_test_donor()

        sender_id = sender.school_id
        receiver_id = receiver.school_id
        hacker_id = hacker.school_id

    with client.session_transaction() as session:
        session["school_id"] = sender_id

    response = client.post(
        "/api/messages",
        json={
            "sender_school_id" : "Random",
            "receiver_school_id" : receiver_id,
            "message" :	"Yo my nigga"
        }
    )
    messages= response.get_json()

    assert response.status_code == 201
    assert messages["message"] == "Message sent successfully"
    assert messages["data"]["sender_school_id"] == sender_id
    assert messages["data"]["receiver_school_id"] == receiver_id


def test_unauthenticated_user_cannot_mark_message_as_read(app, client):
    with app.app_context():
        sender, receiver, hacker = create_test_donor()
        message = Message(
            id= 1,
            sender_school_id= sender.school_id,
            receiver_school_id= receiver.school_id,
            message= "Yo my nigga",
            is_read= False,
            created_at= date(2026, 5, 25)
	)
        sender_id = sender.school_id
        receiver_id = receiver.school_id
        hacker_id = hacker.school_id
        db.session.add(message)
        db.session.commit()

    response = client.put(
        "/api/messages/1/read"
    )
    messages= response.get_json()

    assert response.status_code == 401
    assert messages["error"] == "Authentication required"


    
def test_non_recipient_cannot_mark_message_as_read(app, client):
    with app.app_context():
        sender, receiver, hacker = create_test_donor()
        message = Message(
            id= 1,
            sender_school_id= sender.school_id,
            receiver_school_id= receiver.school_id,
            message= "Yo my nigga",
            is_read= False,
            created_at= date(2026, 5, 25)
        )
        sender_id = sender.school_id
        receiver_id = receiver.school_id
        hacker_id = hacker.school_id
        db.session.add(message)
        db.session.commit()

    with client.session_transaction() as session:
        session["school_id"] = hacker_id

    response = client.put(
        "/api/messages/1/read"
    )

    assert response.status_code == 403
    assert response.get_json()["error"] == "Unauthorized access denied"

    
def test_recipient_can_mark_message_as_read(app, client):
    with app.app_context():
        sender, receiver, hacker = create_test_donor()
        message = Message(
            id= 1,
            sender_school_id= sender.school_id,
            receiver_school_id= receiver.school_id,
            message= "Yo my nigga",
            is_read= False,
            created_at= date(2026, 5, 25)
        )
        sender_id = sender.school_id
        receiver_id = receiver.school_id
        hacker_id = hacker.school_id
        db.session.add(message)
        db.session.commit()

    with client.session_transaction() as session:
        session["school_id"] = receiver_id

    response = client.put(
	"/api/messages/1/read"
    )

    assert response.status_code == 200
    assert response.get_json()["message"] == "Message marked as read"
    assert response.get_json()["is_read"] is True


def test_unauthenticated_user_cannot_delete_conversation(app, client):
    with app.app_context():
        sender, receiver, hacker = create_test_donor()
        message = Message(
            id= 1,
            sender_school_id= sender.school_id,
            receiver_school_id= receiver.school_id,
            message= "Yo my nigga",
            is_read= False,
            created_at= date(2026, 5, 25)
        )
        sender_id = sender.school_id
        receiver_id = receiver.school_id
        hacker_id = hacker.school_id
        db.session.add(message)
        db.session.commit()

    response = client.delete(
        "/api/messages/conversation/TEST001/TEST002"
    )

    assert response.status_code == 401
    assert response.get_json()["error"] == "Authentication required"


def test_non_participant_cannot_delete_conversation(app, client):
    with app.app_context():
        sender, receiver, hacker = create_test_donor()
        message = Message(
            id= 1,
            sender_school_id= sender.school_id,
            receiver_school_id= receiver.school_id,
            message= "Yo my nigga",
            is_read= False,
            created_at= date(2026, 5, 25)
        )
        sender_id = sender.school_id
        receiver_id = receiver.school_id
        hacker_id = hacker.school_id
        db.session.add(message)
        db.session.commit()

    with client.session_transaction() as session:
        session["school_id"] = hacker_id

    response = client.delete(
        "/api/messages/conversation/TEST001/TEST002"
    )

    assert response.status_code == 403
    assert response.get_json()["error"] == "Unauthorized action denied"


def test_participant_can_delete_conversation(app, client):
    with app.app_context():
        sender, receiver, hacker = create_test_donor()
        message = Message(
            id= 1,
            sender_school_id= sender.school_id,
            receiver_school_id= receiver.school_id,
            message= "Yo my nigga",
            is_read= False,
            created_at= date(2026, 5, 25)
        )
        sender_id = sender.school_id
        receiver_id = receiver.school_id
        hacker_id = hacker.school_id
        db.session.add(message)
        db.session.commit()

    with client.session_transaction() as session:
        session["school_id"] = sender_id

    response = client.delete(
        "/api/messages/conversation/TEST001/TEST002"
    )

    assert response.status_code == 200
    assert response.get_json()["message"] == "Conversation deleted successfully"
