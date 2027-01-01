"""The login-token key must never be a value published in the repo."""
import os
import unittest
from unittest.mock import patch

import base  # noqa: F401  (sets the test environment first)
from main import jwt_secret


class JwtSecretTest(unittest.TestCase):
    def test_uses_the_configured_secret(self):
        with patch.dict(os.environ, {"JWT_SECRET_KEY": "configured", "DATABASE_URL": "a"}):
            self.assertEqual(jwt_secret(), "configured")

    def test_missing_or_empty_secret_gives_a_stable_private_key(self):
        with patch.dict(os.environ, {"JWT_SECRET_KEY": "", "DATABASE_URL": "postgresql://one"}):
            first = jwt_secret()
            self.assertEqual(first, jwt_secret())
        with patch.dict(os.environ, {"JWT_SECRET_KEY": "", "DATABASE_URL": "postgresql://two"}):
            second = jwt_secret()
        self.assertEqual(len(first), 64)
        self.assertNotEqual(first, second)


if __name__ == "__main__":
    unittest.main()
