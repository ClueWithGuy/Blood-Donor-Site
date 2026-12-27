from flask import session, jsonify, g
from ..models import Donor
from functools import wraps

def get_current_user():
    school_id = session.get("school_id")
    if school_id is None:
        return None
    donor = Donor.query.filter_by(school_id=school_id).first()

    return donor


def login_required(view_function):

    @wraps(view_function)
    def wrapper(*args, **kwargs):

        current_user = get_current_user()

        if current_user is None:
            return jsonify({
                "error": "Authentication required"
            }), 401

        g.current_user = current_user

        return view_function(*args, **kwargs)

    return wrapper


def is_owner(resource_owner_id):
    return g.current_user.school_id == resource_owner_id


