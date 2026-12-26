"""Tests for the order status lifecycle and stock reservation.

Uses only the standard library (unittest) and an in-memory SQLite database,
so they run without PostgreSQL or extra packages:

    cd backend && python -m unittest discover -s tests
"""
import unittest

from base import MarketplaceTestCase


class OrderStatusTests(MarketplaceTestCase):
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
