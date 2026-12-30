import unittest

from matchco import clean_domain, clean_name, match


def row(i, name, domain="", country=""):
    return {"id": i, "name": name, "domain": domain, "country": country}


class MatchTest(unittest.TestCase):
    def test_cleaning(self):
        self.assertEqual(clean_name("The Acme Co., Ltd"), "acme")
        self.assertEqual(clean_domain("https://www.Acme.com/about"), "acme.com")
        self.assertEqual(clean_domain("facebook.com/acme"), "")

    def test_domain_and_name_match(self):
        out = match([row("a", "Acme Inc", "acme.com")], [row("b", "ACME", "www.acme.com")])
        self.assertEqual(out["a"][1], "b")

    def test_same_name_other_country_is_not_a_match(self):
        self.assertEqual(match([row("a", "Delta Foods", country="AU")],
                               [row("b", "Delta Foods", country="GB")]), {})


if __name__ == "__main__":
    unittest.main()
