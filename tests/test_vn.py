import unittest

import vn


class VnTests(unittest.TestCase):
    def test_has_58_unique_categories(self):
        self.assertEqual(58, len(vn.CATEGORIES))
        self.assertEqual(set(range(1, 59)), {category.id for category in vn.CATEGORIES})

    def test_normalize_domain(self):
        self.assertEqual("example.com", vn.normalize_domain("https://www.example.com/path"))
        self.assertEqual("example.com", vn.normalize_domain("EXAMPLE.COM"))

    def test_reject_invalid_domain(self):
        with self.assertRaises(ValueError):
            vn.normalize_domain("not a domain")

    def test_build_dork(self):
        dork = vn.build_dork("example.com", vn.CATEGORIES[0])
        self.assertTrue(dork.startswith("site:example.com "))
        self.assertIn("filetype:env", dork)


if __name__ == "__main__":
    unittest.main()
