from flask_jwt_extended import JWTManager
from extensions import jwt

from models import User


@jwt.user_lookup_loader
def user_lookup_callback(_jwt_header, jwt_data):
    """Load a `User` for the `current_user` proxy using the token identity.

    The token identity is expected to be the user's id (string or int).
    """
    identity = jwt_data.get("sub")
    if identity is None:
        return None
    try:
        return User.query.get(int(identity))
    except Exception:
        return None


# Every login problem answers 401, which is what tells the client to refresh
# the session or send the person back to the login page.
@jwt.expired_token_loader
def expired_token(_header, _payload):
    return {"error": "Your login has expired. Please log in again."}, 401


@jwt.invalid_token_loader
@jwt.unauthorized_loader
def missing_or_invalid_token(_reason):
    return {"error": "Please log in first."}, 401


@jwt.user_lookup_error_loader
def unknown_user(_header, _payload):
    return {"error": "Please log in first."}, 401
