import os
import string
import sys
import tempfile
import json
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from main import PasswordEntry, PasswordGenerator, PasswordManager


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


class PasswordSecurityRegressionTest(unittest.TestCase):
    def test_generator_rejects_out_of_range_and_invalid_types(self):
        gen = PasswordGenerator()
        self.assertIsNone(gen.generate(3, True, True, True, True))
        self.assertIsNone(gen.generate(257, True, True, True, True))
        self.assertIsNone(gen.generate("16", True, True, True, True))
        self.assertIsNone(gen.generate(16, 1, True, True, True))

    def test_entry_string_and_repr_do_not_leak_password(self):
        secret = "SENTINEL-DO-NOT-LEAK-123!"
        entry = PasswordEntry("test", secret, 5)
        self.assertNotIn(secret, str(entry))
        self.assertNotIn(secret, repr(entry))

    def test_common_and_predictable_passwords_are_penalized(self):
        gen = PasswordGenerator()
        self.assertEqual(gen.get_strength_level("password123"), 1)
        self.assertEqual(gen.get_strength_level("aaaaaaaaaaaa"), 1)
        self.assertEqual(gen.get_strength_level("1234567890"), 1)

    def test_json_vault_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "vault.json")
            manager = PasswordManager(path, master_password="test-master-password")
            self.assertTrue(manager.add("mail: personal", "Pässwörd!123", 4))
            with open(path, "r", encoding="utf-8") as stream:
                stored_text = stream.read()
            self.assertNotIn("Pässwörd!123", stored_text)
            self.assertIn("paze-encrypted-vault", stored_text)
            loaded = PasswordManager(path, master_password="test-master-password")
            self.assertEqual(len(loaded.entries), 1)
            self.assertEqual(loaded.entries[0].name, "mail: personal")
            self.assertEqual(loaded.entries[0].password, "Pässwörd!123")

    def test_corrupt_vault_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "vault.json")
            original = b"{broken json"
            with open(path, "wb") as stream:
                stream.write(original)
            manager = PasswordManager(path, master_password="test-master-password")
            self.assertTrue(manager.load_error)
            self.assertFalse(manager.add("new", "secret", 1))
            with open(path, "rb") as stream:
                self.assertEqual(stream.read(), original)

    def test_entry_names_are_unique_and_validated(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = PasswordManager(os.path.join(directory, "vault.json"), master_password="test-master-password")
            self.assertTrue(manager.add("Mail", "secret1", 1))
            self.assertFalse(manager.add("mail", "secret2", 1))
            self.assertFalse(manager.add("bad\nname", "secret3", 1))
            self.assertFalse(manager.add("x" * 65, "secret4", 1))



    def test_encrypted_vault_rejects_wrong_master_password(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "vault.json")
            manager = PasswordManager(path, master_password="correct-master-password")
            self.assertTrue(manager.add("mail", "private-secret", 4))
            reopened = PasswordManager(path, master_password="wrong-master-password")
            self.assertTrue(reopened.load_error)
            self.assertEqual(reopened.entries, [])

    def test_encrypted_vault_detects_ciphertext_tampering(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "vault.json")
            manager = PasswordManager(path, master_password="test-master-password")
            self.assertTrue(manager.add("mail", "private-secret", 4))
            with open(path, "r", encoding="utf-8") as stream:
                envelope = json.load(stream)
            ciphertext = envelope["ciphertext"]
            envelope["ciphertext"] = ("A" if ciphertext[0] != "A" else "B") + ciphertext[1:]
            with open(path, "w", encoding="utf-8") as stream:
                json.dump(envelope, stream)
            reopened = PasswordManager(path, master_password="test-master-password")
            self.assertTrue(reopened.load_error)

    def test_invalid_strength_input_is_safe(self):
        gen = PasswordGenerator()
        self.assertEqual(gen.get_strength_level(None), 0)
        self.assertEqual(gen.get_strength_level(12345), 0)
        self.assertEqual(gen.get_strength_level(""), 0)

    def test_search_and_lookup_reject_non_string_names(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = PasswordManager(os.path.join(directory, "vault.json"), master_password="test-master-password")
            self.assertTrue(manager.add("Mail", "secret1", 1))
            self.assertEqual(manager.search(None), [])
            self.assertIsNone(manager.get_by_name(None))

    def test_add_and_update_reject_empty_passwords(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = PasswordManager(os.path.join(directory, "vault.json"), master_password="test-master-password")
            self.assertFalse(manager.add("empty", "", 1))
            self.assertTrue(manager.add("mail", "non-empty-secret", 4))
            self.assertFalse(manager.update("mail", "mail", "", 4))
            self.assertEqual(manager.get_by_name("mail").password, "non-empty-secret")

    def test_list_all_returns_detached_entries(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = PasswordManager(os.path.join(directory, "vault.json"), master_password="test-master-password")
            self.assertTrue(manager.add("mail", "original-secret", 4))
            listed = manager.list_all()
            listed[0].password = "mutated-outside-manager"
            listed.append(PasswordEntry("extra", "extra-secret", 1))
            self.assertEqual(manager.get_by_name("mail").password, "original-secret")
            self.assertIsNone(manager.get_by_name("extra"))

    def test_json_vault_version_must_be_an_integer(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "vault.json")
            payload = {"version": True, "entries": []}
            with open(path, "w", encoding="utf-8") as stream:
                json.dump(payload, stream)
            manager = PasswordManager(path, master_password="test-master-password")
            self.assertTrue(manager.load_error)

    def test_load_rejects_duplicate_and_invalid_entry_names(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "vault.json")
            payload = {
                "version": 1,
                "entries": [
                    {"name": "Mail", "password": "secret1", "strength_level": 1},
                    {"name": "mail", "password": "secret2", "strength_level": 1},
                ],
            }
            with open(path, "w", encoding="utf-8") as stream:
                json.dump(payload, stream)
            manager = PasswordManager(path, master_password="test-master-password")
            self.assertTrue(manager.load_error)
            self.assertEqual(manager.entries, [])

    def test_load_clears_previous_error_after_file_is_repaired(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "vault.json")
            with open(path, "w", encoding="utf-8") as stream:
                stream.write("{broken json")
            manager = PasswordManager(path, master_password="test-master-password")
            self.assertTrue(manager.load_error)

            repaired = PasswordManager(os.path.join(directory, "repaired.json"), master_password="test-master-password")
            self.assertTrue(repaired.add("mail", "private-secret", 4))
            with open(os.path.join(directory, "repaired.json"), "rb") as source:
                with open(path, "wb") as destination:
                    destination.write(source.read())

            manager.load()
            self.assertFalse(manager.load_error)
            self.assertEqual(manager.entries[0].password, "private-secret")

    def test_update_and_delete_roll_back_when_save_fails(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "vault.json")
            manager = PasswordManager(path, master_password="test-master-password")
            self.assertTrue(manager.add("mail", "original-secret", 4))
            manager.save = lambda: False

            self.assertFalse(manager.update("mail", "mail-new", "changed-secret", 3))
            self.assertEqual(manager.entries[0].name, "mail")
            self.assertEqual(manager.entries[0].password, "original-secret")

            self.assertFalse(manager.delete("mail"))
            self.assertEqual(len(manager.entries), 1)
            self.assertEqual(manager.entries[0].password, "original-secret")


    def test_all_public_read_accessors_return_detached_entries(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = PasswordManager(os.path.join(directory, "vault.json"), master_password="test-master-password")
            self.assertTrue(manager.add("mail", "original-secret", 4))

            manager.get_by_name("mail").password = "changed-by-lookup"
            manager.search("mail")[0].password = "changed-by-search"
            manager.entries[0].password = "changed-by-property"
            manager.list_all()[0].password = "changed-by-list"

            self.assertEqual(manager.get_by_name("mail").password, "original-secret")

    def test_entry_names_reject_unicode_control_characters(self):
        with tempfile.TemporaryDirectory() as directory:
            manager = PasswordManager(os.path.join(directory, "vault.json"), master_password="test-master-password")
            self.assertFalse(manager.add("mail\u0085header", "secret", 1))
            self.assertFalse(manager.add("mail\u009f", "secret", 1))
            self.assertTrue(manager.add("valid-mail", "secret", 1))

    def test_encrypted_vault_version_must_be_an_integer(self):
        with tempfile.TemporaryDirectory() as directory:
            path = os.path.join(directory, "vault.json")
            manager = PasswordManager(path, master_password="test-master-password")
            self.assertTrue(manager.add("mail", "private-secret", 4))
            with open(path, "r", encoding="utf-8") as stream:
                envelope = json.load(stream)
            envelope["version"] = 2.0
            with open(path, "w", encoding="utf-8") as stream:
                json.dump(envelope, stream)
            reopened = PasswordManager(path, master_password="test-master-password")
            self.assertTrue(reopened.load_error)
            self.assertEqual(reopened.entries, [])

    def test_uppercase_and_mixed_case_sequences_are_penalized(self):
        gen = PasswordGenerator()
        self.assertEqual(gen.get_strength_level("ABCDEFGHIJKL"), 1)
        self.assertEqual(gen.get_strength_level("AbCdEfGhIjKl"), 1)
        self.assertEqual(gen.get_strength_level("QWERTYUIOP"), 1)

if __name__ == "__main__":
    unittest.main()
