from flask import Blueprint, jsonify, request, g

from ..database import db
from ..models import Donor, Message
from ..auth.utils import login_required

messages_bp = Blueprint("messages", __name__)

@messages_bp.route("/api/messages", methods=["GET"])
@login_required
def get_messages():
    school_id = g.current_user.school_id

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
@login_required
def create_message():
    data = request.get_json() or {}
    sender = g.current_user

    required_fields = [
        "receiver_school_id",
        "message"
    ]

    for field in required_fields:
        if not data.get(field):
            return jsonify({
                "error": f"{field} is required"
            }), 400

    if sender.school_id == data["receiver_school_id"]:
        return jsonify({
            "error": "You cannot message yourself"
        }), 400

    receiver = Donor.query.filter_by(
        school_id=data["receiver_school_id"]
    ).first()

    if not receiver:
        return jsonify({
            "error": "Receiver not found"
        }), 404

    new_message = Message(
        sender_school_id=sender.school_id,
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
@login_required
def mark_message_read(message_id):
    logged_user = g.current_user.school_id
    message = Message.query.get(message_id)

    if not message:
        return jsonify({
            "error": "Message not found"
        }), 404

    if message.receiver_school_id != logged_user:
        return({
            "error" : "Unauthorized access denied"
        }), 403

    message.is_read = True
    db.session.commit()

    return jsonify({
        "message": "Message marked as read",
        "id": message.id,
        "is_read": message.is_read
    }), 200


@messages_bp.route("/api/messages/conversation/<school_id>/<other_school_id>", methods=["DELETE"])
@login_required
def delete_conversation(school_id, other_school_id):
    logged_user = g.current_user.school_id
    if school_id != logged_user:
        return jsonify({
            "error" : "Unauthorized action denied"
        }), 403
        
    other_donor = Donor.query.filter_by(
        school_id=other_school_id
    ).first()

    if not other_donor:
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


