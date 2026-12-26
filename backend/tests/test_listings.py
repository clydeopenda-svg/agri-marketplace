"""Tests for browsing and managing produce listings.

    cd backend && python -m unittest discover -s tests
"""
import unittest

from base import MarketplaceTestCase


class ListingTests(MarketplaceTestCase):
    def _create(self, headers=None, **changes):
        listing = {
            "name": "Mangoes",
            "category": "Fruits",
            "price_per_unit": 25,
            "unit": "piece",
            "quantity_available": 30,
            **changes,
        }
        return self.client.post("/api/produce", json=listing, headers=headers or self.farmer)

    def _names(self, query=""):
        return [item["name"] for item in self.client.get(f"/api/produce{query}").get_json()["items"]]

    def test_public_listing_hides_private_farmer_details(self):
        self._place_order(2)
        item = self.client.get("/api/produce").get_json()["items"][0]
        self.assertEqual(set(item["farmer"]), {"id", "name", "location"})
        self.assertNotIn("order_items", item)

    def test_search_matches_crop_name(self):
        self._create()
        self.assertEqual(self._names("?q=mango"), ["Mangoes"])

    def test_sort_by_price(self):
        self._create()
        self.assertEqual(self._names("?sort=price_low"), ["Mangoes", "Tomatoes"])
        self.assertEqual(self._names("?sort=price_high"), ["Tomatoes", "Mangoes"])

    def test_bad_numbers_are_rejected(self):
        for changes in (
            {"price_per_unit": -5},
            {"price_per_unit": 0},
            {"price_per_unit": "cheap"},
            {"quantity_available": -1},
            {"quantity_available": "nan"},
        ):
            with self.subTest(changes):
                self.assertEqual(self._create(**changes).status_code, 400)

    def test_farmer_can_edit_own_listing(self):
        res = self.client.put(f"/api/produce/{self.produce_id}", json={"price_per_unit": 65}, headers=self.farmer)
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json()["price_per_unit"], 65)

    def test_other_farmers_cannot_edit_or_delete(self):
        other = self._register("other@example.com", "farmer")
        url = f"/api/produce/{self.produce_id}"
        self.assertEqual(self.client.put(url, json={"price_per_unit": 1}, headers=other).status_code, 403)
        self.assertEqual(self.client.delete(url, headers=other).status_code, 403)

    def test_listing_with_orders_cannot_be_deleted(self):
        self._place_order(2)
        res = self.client.delete(f"/api/produce/{self.produce_id}", headers=self.farmer)
        self.assertEqual(res.status_code, 409)

    def test_listing_without_orders_can_be_deleted(self):
        res = self.client.delete(f"/api/produce/{self.produce_id}", headers=self.farmer)
        self.assertEqual(res.status_code, 200)

    def test_order_lines_name_the_crop(self):
        self._place_order(2)
        line = self.client.get("/api/orders", headers=self.buyer).get_json()["items"][0]["items"][0]
        self.assertEqual((line["produce_name"], line["unit"]), ("Tomatoes", "kg"))


if __name__ == "__main__":
    unittest.main()
