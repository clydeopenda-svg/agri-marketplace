"""A bad login must answer 401, not 500, also outside Flask's testing mode."""
import unittest
from datetime import timedelta

from base import MarketplaceTestCase, app
from flask_jwt_extended import create_access_token


class LoginErrorTest(MarketplaceTestCase):
    def setUp(self):
        super().setUp()
        # Testing mode hides the bug this guards against.
        app.config["TESTING"] = False

    def status(self, token=None):
        headers = {"Authorization": f"Bearer {token}"} if token else {}
        return app.test_client().get("/api/orders", headers=headers).status_code

    def test_missing_login(self):
        self.assertEqual(self.status(), 401)

    def test_expired_login(self):
        with app.app_context():
            token = create_access_token(identity="1", expires_delta=timedelta(seconds=-10))
        self.assertEqual(self.status(token), 401)

    def test_login_signed_with_an_old_key(self):
        with app.app_context():
            key = app.config["JWT_SECRET_KEY"]
            app.config["JWT_SECRET_KEY"] = "an-older-key-that-is-long-enough-for-hs256"
            token = create_access_token(identity="1")
            app.config["JWT_SECRET_KEY"] = key
        self.assertEqual(self.status(token), 401)

    def test_deleted_user(self):
        with app.app_context():
            token = create_access_token(identity="999999")
        self.assertEqual(self.status(token), 401)


if __name__ == "__main__":
    unittest.main()
