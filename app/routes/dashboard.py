from flask import Blueprint, jsonify, session
from ..models import Donor, Donation, BloodRequest, Message

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/api/dashboard/<school_id>", methods=["GET"])
def get_dashboard(school_id):

    if session.get("school_id") is None:
        return jsonify({
            "error" : "Empty session"
        }), 401

    if session["school_id"] != school_id:
        return jsonify({
            "error" : "Invalid session"
        }), 403

    donor = Donor.query.filter_by(
        school_id=school_id
    ).first()

    if not donor:
        return jsonify({
            "error": "Donor not found"
        }), 404

    donations = Donation.query.filter_by(
        donor_school_id=school_id
    ).order_by(
        Donation.donation_date.desc()
    ).all()

    open_requests = BloodRequest.query.filter_by(
        status="open"
    ).order_by(
        BloodRequest.created_at.desc()
    ).all()

    unread_messages = Message.query.filter_by(
        receiver_school_id=school_id,
        is_read=False
    ).count()

    available_donors = Donor.query.filter_by(
        is_active=True
    ).count()

    donation_count = len(donations)

    badges = {
        "first_pint": donation_count >= 1,
        "regular": donation_count >= 3,
        "recruiter": False
    }

    return jsonify({
        "donor": {
            "school_id": donor.school_id,
            "name": donor.name,
            "email": donor.email,
            "cellphone": donor.cellphone,
            "blood_group": donor.blood_group,
            "is_active": donor.is_active
        },

        "donations": [
            {
                "id": donation.id,
                "donation_date": donation.donation_date.isoformat(),
                "notes": donation.notes
            }
            for donation in donations
        ],

        "open_requests": [
            {
                "id": blood_request.id,
                "patient_name": blood_request.patient_name,
                "blood_group": blood_request.blood_group,
                "hospital": blood_request.hospital,
                "contact": blood_request.contact,
                "urgency": blood_request.urgency,
                "status": blood_request.status,
                "created_at": blood_request.created_at.isoformat()
            }
            for blood_request in open_requests
        ],

        "stats": {
            "open_requests": len(open_requests),
            "available_donors": available_donors,
            "unread_messages": unread_messages,
            "donation_count": donation_count
        },

        "badges": badges
    }), 200

