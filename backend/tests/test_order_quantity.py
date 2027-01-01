from base import MarketplaceTestCase


class OrderQuantityTests(MarketplaceTestCase):
    def test_quantities_that_are_not_real_numbers_leave_the_stock_alone(self):
        for quantity in ("nan", "inf", "-inf", "lots", 0, -1):
            with self.subTest(quantity=quantity):
                res = self.client.post(
                    "/api/orders",
                    json={"items": [{"produce_id": self.produce_id, "quantity": quantity}]},
                    headers=self.buyer,
                )
                self.assertEqual(res.status_code, 400)
                self.assertEqual(self._stock(), 10)
