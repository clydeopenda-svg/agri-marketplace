import hashlib
import hmac
import os

from dotenv import load_dotenv
from flask import Flask
from flask_restful import Api

from controllers.auth_controller import LoginResource, RegisterResource, RefreshResource
from controllers.order_controller import OrderListResource, OrderResource
from controllers.produce_controller import ProduceListResource, ProduceResource
from extensions import cors, db, jwt, ma, migrate

load_dotenv()


def jwt_secret():
    """Key that signs login tokens. Never a value someone can read in this repo.

    Uses JWT_SECRET_KEY when it is set. Otherwise a deployed app gets a key
    derived from its private DATABASE_URL, which is the same in every worker
    and after every restart.
    """
    secret = os.getenv("JWT_SECRET_KEY")
    if secret:
        return secret
    db_url = os.getenv("DATABASE_URL")
    if db_url:
        return hmac.new(db_url.encode(), b"agri-marketplace-jwt", hashlib.sha256).hexdigest()
    return "local-development-only-not-used-when-deployed"


def create_app():
    app = Flask(__name__)
    db_url = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/agri_marketplace",
    )
    # Some hosts hand out "postgres://", which SQLAlchemy 2 rejects.
    if db_url.startswith("postgres://"):
        db_url = db_url.replace("postgres://", "postgresql://", 1)
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    # Hosted Postgres (Neon, Render) closes idle connections; test each one
    # before use so the first request after a quiet spell doesn't 500.
    app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {"pool_pre_ping": True, "pool_recycle": 280}
    app.config["JWT_SECRET_KEY"] = jwt_secret()
    # Without this, Flask-RESTful turns a missing or expired login into a 500,
    # and the client never refreshes the session.
    app.config["PROPAGATE_EXCEPTIONS"] = True

    db.init_app(app)
    migrate.init_app(app, db)
    ma.init_app(app)
    jwt.init_app(app)
    # Register auth helpers (user lookup) after JWT init
    import auth  # noqa: F401
    cors.init_app(app)

    api = Api(app)
    api.add_resource(RegisterResource, "/api/register")
    api.add_resource(LoginResource, "/api/login")
    api.add_resource(RefreshResource, "/api/refresh")
    api.add_resource(ProduceListResource, "/api/produce")
    api.add_resource(ProduceResource, "/api/produce/<int:produce_id>")
    api.add_resource(OrderListResource, "/api/orders")
    api.add_resource(OrderResource, "/api/orders/<int:order_id>")

    from models import Order, OrderItem, Produce, User  # noqa: F401

    @app.get("/")
    @app.get("/api/health")
    def health():
        """Uptime check: says whether the app and its database are reachable."""
        try:
            db.session.execute(db.text("SELECT 1"))
            return {"status": "ok", "database": "ok"}, 200
        except Exception as exc:  # report, don't crash
            db.session.rollback()
            return {"status": "degraded", "database": type(exc).__name__}, 503

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)