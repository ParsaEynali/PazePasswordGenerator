import os
import string
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from main import PasswordGenerator


class PasswordGeneratorTest(unittest.TestCase):
    def setUp(self):
        self.gen = PasswordGenerator()

    def test_respects_requested_length(self):
        for length in (4, 8, 12, 16, 20, 40):
            with self.subTest(length=length):
                self.assertEqual(len(self.gen.generate(length, True, True, True, True)), length)

    def test_includes_every_selected_character_pool(self):
        for _ in range(20):
            password = self.gen.generate(20, True, True, True, True)
            self.assertTrue(any(c in string.ascii_lowercase for c in password))
            self.assertTrue(any(c in string.ascii_uppercase for c in password))
            self.assertTrue(any(c in string.digits for c in password))
            self.assertTrue(any(c in "!@#$%^&*()-_=+[]{};:,.?/<>" for c in password))

    def test_uses_only_allowed_characters(self):
        allowed = set(string.ascii_letters + string.digits)
        for _ in range(20):
            password = self.gen.generate(24, True, True, True, False)
            self.assertTrue(set(password) <= allowed, f"unexpected symbol in {password!r}")

    def test_returns_none_for_impossible_configuration(self):
        self.assertIsNone(self.gen.generate(0, True, True, True, True))
        self.assertIsNone(self.gen.generate(1, True, True, True, True))
        self.assertIsNone(self.gen.generate(10, False, False, False, False))

    def test_generated_passwords_are_random(self):
        passwords = {self.gen.generate(16, True, True, True, True) for _ in range(20)}
        self.assertGreater(len(passwords), 15, "generator repeats passwords too often")

    def test_strength_levels(self):
        cases = [
            ("aaaaaaaa", 1),
            ("aaaaaaaaaaaa", 1),
            ("Aa1!aaaa", 3),
            ("Aa1!aaaaaaaa", 4),
            ("Aa1!" * 5, 5),
        ]
        for password, expected in cases:
            with self.subTest(password=password):
                self.assertEqual(self.gen.get_strength_level(password), expected)


if __name__ == "__main__":
    unittest.main()
