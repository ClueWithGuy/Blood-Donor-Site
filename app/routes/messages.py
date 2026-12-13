from flask import Blueprint, jsonify, request

from ..database import db
from ..models import Donor, Message

messages_bp = Blueprint("messages", __name__)

@messages_bp.route("/api/messages", methods=["GET"])
def get_messages():
    school_id = request.args.get("school_id")

    if not school_id:
        return jsonify({
            "error": "school_id is required"
        }), 400

    donor = Donor.query.filter_by(
        school_id=school_id
    ).first()

    if not donor:
        return jsonify({
            "error": "Donor not found"
        }), 404

    messages = Message.query.filter(
        (Message.sender_school_id == school_id) |
        (Message.receiver_school_id == school_id)
    ).order_by(
        Message.created_at.desc()
    ).all()

    message_list = []

    for message in messages:
        message_list.append({
            "id": message.id,
            "sender_school_id": message.sender_school_id,
            "receiver_school_id": message.receiver_school_id,
            "message": message.message,
            "is_read": message.is_read,
            "created_at": message.created_at.isoformat()
        })

    unread_count = Message.query.filter_by(
        receiver_school_id=school_id,
        is_read=False
    ).count()

    return jsonify({
        "messages": message_list,
        "unread_count": unread_count
    }), 200


@messages_bp.route("/api/messages", methods=["POST"])
def create_message():
    data = request.get_json() or {}

    required_fields = [
        "sender_school_id",
        "receiver_school_id",
        "message"
    ]

    for field in required_fields:
        if not data.get(field):
            return jsonify({
                "error": f"{field} is required"
            }), 400

    if data["sender_school_id"] == data["receiver_school_id"]:
        return jsonify({
            "error": "You cannot message yourself"
        }), 400

    sender = Donor.query.filter_by(
        school_id=data["sender_school_id"]
    ).first()

    receiver = Donor.query.filter_by(
        school_id=data["receiver_school_id"]
    ).first()

    if not sender or not receiver:
        return jsonify({
            "error": "Sender or receiver not found"
        }), 404

    new_message = Message(
        sender_school_id=data["sender_school_id"],
        receiver_school_id=data["receiver_school_id"],
        message=data["message"]
    )

    db.session.add(new_message)
    db.session.commit()

    return jsonify({
        "message": "Message sent successfully",
        "data": {
            "id": new_message.id,
            "sender_school_id": new_message.sender_school_id,
            "receiver_school_id": new_message.receiver_school_id,
            "message": new_message.message,
            "is_read": new_message.is_read,
            "created_at": new_message.created_at.isoformat()
        }
    }), 201


@messages_bp.route("/api/messages/<int:message_id>/read", methods=["PUT"])
def mark_message_read(message_id):
    message = Message.query.get(message_id)

    if not message:
        return jsonify({
            "error": "Message not found"
        }), 404

    message.is_read = True

    db.session.commit()

    return jsonify({
        "message": "Message marked as read",
        "id": message.id,
        "is_read": message.is_read
    }), 200


@messages_bp.route("/api/messages/conversation/<school_id>/<other_school_id>", methods=["DELETE"])
def delete_conversation(school_id, other_school_id):
    donor = Donor.query.filter_by(
        school_id=school_id
    ).first()

    other_donor = Donor.query.filter_by(
        school_id=other_school_id
    ).first()

    if not donor or not other_donor:
        return jsonify({
            "error": "Donor not found"
        }), 404

    messages = Message.query.filter(
        (
            (Message.sender_school_id == school_id) &
            (Message.receiver_school_id == other_school_id)
        ) |
        (
            (Message.sender_school_id == other_school_id) &
            (Message.receiver_school_id == school_id)
        )
    ).all()

    if not messages:
        return jsonify({
            "error": "Conversation not found"
        }), 404

    for message in messages:
        db.session.delete(message)

    db.session.commit()

    return jsonify({
        "message": "Conversation deleted successfully"
    }), 200


