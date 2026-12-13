from flask import Blueprint, jsonify, request

from ..database import db
from ..models import Donor, Donation, BloodRequest

donations_bp = Blueprint("donations", __name__)

@donations_bp.route("/api/donors/<school_id>/donations", methods=["GET"])
def get_donations(school_id):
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

    donation_list = []

    for donation in donations:
        donation_list.append({
            "id": donation.id,
            "donation_date": donation.donation_date.isoformat(),
            "notes": donation.notes
        })

    return jsonify(donation_list), 200


@donations_bp.route("/api/donors/<school_id>/donations", methods=["POST"])
def create_donation(school_id):
    donor = Donor.query.filter_by(
        school_id=school_id
    ).first()

    if not donor:
        return jsonify({
            "error": "Donor not found"
        }), 404

    data = request.get_json() or {}

    request_id = data.get("request_id")

    blood_request = BloodRequest.query.get(request_id)

    if not blood_request:
        return jsonify({
            "error": "Blood request not found"
        }), 404

    if blood_request.status != "open":
        return jsonify({
            "error": "This request has already been accepted"
        }), 409

    donation = Donation(
        donor_school_id=school_id,
        request_id=request_id,
        notes="You accepted a blood donation request"
    )

    blood_request.status = "accepted"

    db.session.add(donation)
    db.session.commit()

    return jsonify({
        "message": "Donation logged successfully",
        "donation": {
            "id": donation.id,
            "donation_date": donation.donation_date.isoformat(),
            "notes": donation.notes
        }
    }), 201


@donations_bp.route(
    "/api/donors/<school_id>/donations/<int:donation_id>",
    methods=["DELETE"]
)
def delete_donation(school_id, donation_id):
    donation = Donation.query.filter_by(
        id=donation_id,
        donor_school_id=school_id
    ).first()

    if not donation:
        return jsonify({
            "error": "Donation log not found"
        }), 404

    db.session.delete(donation)
    db.session.commit()

    return jsonify({
        "message": "Donation log deleted successfully"
    }), 200
