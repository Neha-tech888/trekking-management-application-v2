from functools import wraps
from flask import jsonify

from flask_jwt_extended import (
    get_jwt,
    verify_jwt_in_request,
)


def role_required(*allowed_roles):
    """
    Allow access only to users whose role is included
    in allowed_roles.

    Example:
    @role_required("admin")
    """

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            verify_jwt_in_request()

            claims = get_jwt()

            current_role = claims.get("role")


            if current_role not in allowed_roles:

                return jsonify(
                    {
                        "message":
                        (
                            "You do not have permission "
                            "to access this resource."
                        )
                    }
                ), 403


            return function(*args, **kwargs)


        return wrapper


    return decorator