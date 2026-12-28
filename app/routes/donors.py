from flask import Blueprint, request, jsonify, current_app, abort

from ..models import Donor
from ..database import db
from ..auth.utils import login_required, is_owner

donors_bp = Blueprint("donors", __name__)

@donors_bp.route("/api/donors", methods=["GET"])
def get_donors():
    query = Donor.query

    name = request.args.get("name")
    department = request.args.get("department")
    blood_group = request.args.get("blood_group")
    is_active = request.args.get("is_active")

    if name:
        query = query.filter(Donor.name == name)
    if department:
        query = query.filter(Donor.department == department)
    if blood_group:
        query = query.filter(Donor.blood_group == blood_group)
    if is_active:
        is_active = is_active.lower() == "true"
        query = query.filter(Donor.is_active == is_active)

    donors = query.all()

    return jsonify([
        {
            "school_id": donor. school_id,
            "name": donor.name,
            "gender": donor.gender,
            "batch": donor.batch,
            "department": donor.department,
            "blood_group": donor.blood_group,
            "cellphone":donor.cellphone,
            "email": donor.email,
            "address": donor.address,
            "is_active": donor.is_active
        }
        for donor in donors
    ]), 200


@donors_bp.route("/api/donors/<school_id>", methods=["GET"])
def get_donor(school_id):
    donor = Donor.query.filter_by(
        school_id=school_id
    ).first()

    if not donor:
        return jsonify({
            "error": "donor not found"
        }), 404

    return jsonify({
        "school_id": donor.school_id,
        "name": donor.name,
        "email": donor.email,
        "cellphone": donor.cellphone,
        "blood_group": donor.blood_group,
        "is_active": donor.is_active,
    }), 200


@donors_bp.route("/api/donors/<school_id>", methods=["PUT"])
@login_required
def update_donor(school_id):
    if not is_owner(school_id):
        return jsonify({
            "error" : "You are not authorized to modify this donor"
        }), 403

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({
            "error" : "Request body must be a valid JSON object"
        }), 400

    donor = Donor.query.filter_by(
        school_id = school_id
    ).first()

    if not donor:
        return jsonify({
            "error": "Donor not found"
        }), 404

    if data.get("name"):
        donor.name = data["name"]
    if data.get("email"):
        donor.email = data["email"]
    if data.get("cellphone"):
        donor.cellphone = data["cellphone"]
    if data.get("blood_group"):
        donor.blood_group = data["blood_group"]

    db.session.commit()

    return jsonify({
        "message": "Donor updated successfully",
        "school_id": school_id
    }), 200



@donors_bp.route("/api/donors/<school_id>/availability", methods=["PUT"])
@login_required
def update_availability(school_id):
    if not is_owner(school_id):
        return jsonify({
            "error" : "You are not authorized to modify this donor"
        }), 403

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({
            "error" : "Request body must be a valid JSON object"
        }), 400

    donor = Donor.query.filter_by(
        school_id=school_id
    ).first()

    if not donor:
        return jsonify({
            "error": "Donor not found"
        }), 404

    if "is_active" not in data:
        return jsonify({
            "error": "is_active is required"
        }), 400

    donor.is_active = data["is_active"]

    db.session.commit()

    return jsonify({
        "message" : "Donor availability updated successfully",
        "school_id": donor.school_id,
        "is_active": donor.is_active
    }), 200



@donors_bp.route("/api/dev/delete-donor/<school_id>", methods=["DELETE"])
def dev_delete_donor(school_id):

    if not current_app.config["ENABLE_DEV_ROUTES"]:
        abort(404)
    donor = Donor.query.filter_by(school_id=school_id).first()

    if not donor:
        return jsonify({
            "error": "Donor not found"
        }), 404

    db.session.delete(donor)
    db.session.commit()

    return jsonify({
        "message": "Donor deleted successfully"
    }), 200

