from flask import Blueprint, jsonify, request

from ..database import db
from ..models import BloodRequest

requests_bp = Blueprint("requests", __name__)

@requests_bp.route("/api/requests", methods=["GET"])
def get_requests():
    requests = BloodRequest.query.filter_by(
        status="open"
    ).order_by(
        BloodRequest.created_at.desc()
    ).all()

    request_list = []

    for blood_request in requests:
        request_list.append({
            "id": blood_request.id,
            "patient_name": blood_request.patient_name,
            "blood_group": blood_request.blood_group,
            "hospital": blood_request.hospital,
            "gender": blood_request.gender,
            "contact": blood_request.contact,
            "urgency": blood_request.urgency,
            "status": blood_request.status,
            "created_at": blood_request.created_at.isoformat()
        })

    return jsonify(request_list), 200


@requests_bp.route("/api/requests", methods=["POST"])
def create_request():
    data = request.get_json() or {}

    required_fields = [
        "patient_name",
        "blood_group",
        "hospital",
        "gender",
        "contact"
    ]

    for field in required_fields:
        if not data.get(field):
            return jsonify({
                "error": f"{field} is required"
            }), 400

    blood_request = BloodRequest(
        patient_name=data["patient_name"],
        blood_group=data["blood_group"],
        hospital=data["hospital"],
        gender=data["gender"],
        contact=data["contact"],
        urgency=data.get("urgency", "normal"),
        status="open"
    )

    db.session.add(blood_request)
    db.session.commit()

    return jsonify({
        "message": "Blood request created successfully",
        "request": {
            "patient_name": blood_request.patient_name,
            "blood_group": blood_request.blood_group,
            "hospital": blood_request.hospital,
            "gender": blood_request.gender,
            "urgency": blood_request.urgency,
            "status": blood_request.status
        }
    }), 201
