from flask import Blueprint, jsonify, request, session
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import date

from ..database import db
from ..models import Donor

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/api/register", methods=["POST"])
def register():
    data = request.get_json()
    
    required_fields = [
        "school_id",
        "name",
        "date_of_birth",
        "gender",
        "batch",
        "department",
        "email",
        "password",
        "cellphone",
        "blood_group",
        "address"
    ]

    for field in required_fields:
        if not data.get(field):
            return jsonify({
                "error" : f"{field} is required",
            }), 400

    password_hash = generate_password_hash(data["password"])

    existing_donor = Donor.query.filter((Donor.school_id == data["school_id"]) | (Donor.email == data["email"])).first()
    if existing_donor:
        return jsonify({
            "error": "School ID or email is already registered",
        }), 409

    try:
        date_of_birth = date.fromisoformat(data["date_of_birth"])
    except ValueError:
        return jsonify({
            "error": "date_of_birth must be in YYYY-MM-DD format"
        }), 400

    today = date.today()
    age = today.year - date_of_birth.year

    if (today.month, today.day) < (
        date_of_birth.month,
        date_of_birth.day
    ):
        age -= 1

    if age < 18:
        return jsonify({
            "error": "You must be at least 18 years old to register"
        }), 400

    donor = Donor(
        school_id = data["school_id"],
        name = data["name"],
        date_of_birth = date_of_birth,
        gender = data["gender"],
        batch = data["batch"],
        department = data["department"],
        email = data["email"],
        password_hash = password_hash,
        cellphone = data["cellphone"],
        blood_group = data["blood_group"],
        address = data["address"]
    )

    db.session.add(donor)
    db.session.commit()

    return jsonify({
        "message" : "Donor Registered Successfully",
        "school_id" : donor.school_id
    }), 201



@auth_bp.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()

    school_id = data.get("school_id")
    password = data.get("password")

    if not school_id or not password:
        return jsonify({
            "error" : "School ID or password are required"
        }), 400

    donor = Donor.query.filter_by(school_id=school_id).first()

    if not donor:
        return jsonify({
            "error" : "Invalid school ID or password"
        }), 401

    if not check_password_hash(donor.password_hash, password):
        return jsonify({
            "error" : "Invalid school ID or password"
        }), 401
    session["school_id"] = donor.school_id

    return jsonify({
        "message" : "Login Successful",
        "school_id" : donor.school_id,
        "name" : donor.name,
        "email" : donor.email
    }), 200


@auth_bp.route("/api/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({
        "message" : "Logout Successful"
    }), 200
