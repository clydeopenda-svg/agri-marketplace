"""Shared setup: an in-memory SQLite app with a farmer, a buyer and one listing."""
import os
import unittest

# main.py builds the app at import time from DATABASE_URL, so point it at an
# in-memory database before importing. load_dotenv() never overrides
# variables that are already set, so a local .env cannot redirect the tests.
os.environ["DATABASE_URL"] = "sqlite://"
os.environ["JWT_SECRET_KEY"] = "test-secret-key-that-is-long-enough-for-hs256"

from main import app  # noqa: E402
from extensions import db  # noqa: E402
from models import Produce  # noqa: E402


class MarketplaceTestCase(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.ctx = app.app_context()
        self.ctx.push()
        db.drop_all()
        db.create_all()
        self.client = app.test_client()

        self.farmer = self._register("farmer@example.com", "farmer")
        self.buyer = self._register("buyer@example.com", "buyer")

        res = self.client.post(
            "/api/produce",
            json={
                "name": "Tomatoes",
                "category": "vegetables",
                "price_per_unit": 50,
                "unit": "kg",
                "quantity_available": 10,
            },
            headers=self.farmer,
        )
        self.assertEqual(res.status_code, 201)
        self.produce_id = res.get_json()["id"]

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def _register(self, email, role):
        res = self.client.post(
            "/api/register",
            json={"name": role.title(), "email": email, "password": "pw", "role": role},
        )
        self.assertEqual(res.status_code, 201)
        return {"Authorization": f"Bearer {res.get_json()['access_token']}"}

    def _place_order(self, quantity=4):
        res = self.client.post(
            "/api/orders",
            json={"items": [{"produce_id": self.produce_id, "quantity": quantity}]},
            headers=self.buyer,
        )
        self.assertEqual(res.status_code, 201)
        return res.get_json()["id"]

    def _set_status(self, order_id, status, headers):
        return self.client.patch(f"/api/orders/{order_id}", json={"status": status}, headers=headers)

    def _stock(self):
        return db.session.get(Produce, self.produce_id).quantity_available
