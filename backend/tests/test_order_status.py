"""Tests for the order status lifecycle and stock reservation.

Uses only the standard library (unittest) and an in-memory SQLite database,
so they run without PostgreSQL or extra packages:

    cd backend && python -m unittest discover -s tests
"""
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


class OrderStatusTests(unittest.TestCase):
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

    def test_placing_an_order_reserves_stock(self):
        self._place_order(4)
        self.assertEqual(self._stock(), 6)

    def test_buyer_cancelling_pending_order_restores_stock(self):
        order_id = self._place_order(4)
        res = self._set_status(order_id, "cancelled", self.buyer)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(self._stock(), 10)

    def test_farmer_cancelling_confirmed_order_restores_stock(self):
        order_id = self._place_order(4)
        self.assertEqual(self._set_status(order_id, "confirmed", self.farmer).status_code, 200)
        self.assertEqual(self._set_status(order_id, "cancelled", self.farmer).status_code, 200)
        self.assertEqual(self._stock(), 10)

    def test_cancelled_order_cannot_be_reopened(self):
        order_id = self._place_order(4)
        self._set_status(order_id, "cancelled", self.buyer)
        res = self._set_status(order_id, "confirmed", self.farmer)
        self.assertEqual(res.status_code, 409)
        self.assertEqual(self._stock(), 10)

    def test_cancelling_twice_does_not_restore_stock_twice(self):
        order_id = self._place_order(4)
        self._set_status(order_id, "cancelled", self.buyer)
        res = self._set_status(order_id, "cancelled", self.farmer)
        self.assertEqual(res.status_code, 409)
        self.assertEqual(self._stock(), 10)

    def test_delivered_order_cannot_be_cancelled(self):
        order_id = self._place_order(4)
        self._set_status(order_id, "confirmed", self.farmer)
        self._set_status(order_id, "delivered", self.farmer)
        res = self._set_status(order_id, "cancelled", self.farmer)
        self.assertEqual(res.status_code, 409)
        self.assertEqual(self._stock(), 6)

    def test_buyer_cannot_cancel_confirmed_order(self):
        order_id = self._place_order(4)
        self._set_status(order_id, "confirmed", self.farmer)
        res = self._set_status(order_id, "cancelled", self.buyer)
        self.assertEqual(res.status_code, 409)
        self.assertEqual(self._stock(), 6)

    def test_pending_order_cannot_skip_to_delivered(self):
        order_id = self._place_order(4)
        res = self._set_status(order_id, "delivered", self.farmer)
        self.assertEqual(res.status_code, 409)


if __name__ == "__main__":
    unittest.main()
