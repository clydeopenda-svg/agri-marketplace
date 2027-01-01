from base import MarketplaceTestCase
from extensions import db
from models import User


class EmailMatchingTests(MarketplaceTestCase):
    def login(self, email):
        return self.client.post("/api/login", json={"email": email, "password": "pw"})

    def register(self, email):
        return self.client.post(
            "/api/register", json={"name": "Ann", "email": email, "password": "pw", "role": "buyer"}
        )

    def test_login_ignores_capitals_and_spaces(self):
        self.assertEqual(self.login(" Buyer@Example.com ").status_code, 200)

    def test_accounts_saved_with_capitals_still_work(self):
        user = User(name="Old", email="Old@Example.com", role="buyer")
        user.set_password("pw")
        db.session.add(user)
        db.session.commit()
        self.assertEqual(self.login("old@example.com").status_code, 200)
        self.assertEqual(self.register("OLD@example.com").status_code, 409)

    def test_older_accounts_that_differ_only_by_capitals_stay_separate(self):
        other = User(name="Other", email="BUYER@example.com", role="buyer")
        other.set_password("different")
        db.session.add(other)
        db.session.commit()
        res = self.client.post("/api/login", json={"email": "BUYER@example.com", "password": "different"})
        self.assertEqual(res.status_code, 200)
        self.assertEqual(self.login("buyer@example.com").status_code, 200)

    def test_the_same_email_cannot_register_twice_with_other_capitals(self):
        self.assertEqual(self.register("BUYER@example.com").status_code, 409)

    def test_register_needs_a_real_email(self):
        self.assertEqual(self.register("ann").status_code, 400)
