import unittest

from update_dependents import is_lower, make_slug, replace_versions

ITEMS = [("TSQR.Common", "1.4.0"), ("TSQR.Common.WebApi", "1.5.0")]


class VersionCompareTests(unittest.TestCase):
    def test_patch_is_lower(self):
        self.assertTrue(is_lower("1.4.1", "1.5.0"))

    def test_numeric_not_text_compare(self):
        self.assertFalse(is_lower("1.10.0", "1.9.0"))
        self.assertTrue(is_lower("1.9.0", "1.10.0"))

    def test_equal_is_not_lower(self):
        self.assertFalse(is_lower("1.5.0", "1.5.0"))

    def test_prerelease_is_ignored(self):
        self.assertFalse(is_lower("1.5.0-beta.1", "1.5.0"))
        self.assertTrue(is_lower("1.4.0-beta.1", "1.5.0"))


class SlugTests(unittest.TestCase):
    def test_slug(self):
        self.assertEqual(make_slug(ITEMS), "tsqr-common-1-4-0-tsqr-common-webapi-1-5-0")

    def test_slug_single(self):
        self.assertEqual(make_slug([("TSQR.Common.WebApi", "1.5.0")]), "tsqr-common-webapi-1-5-0")


class ReplaceTests(unittest.TestCase):
    def test_package_reference_version_after_include(self):
        text = '<PackageReference Include="TSQR.Common.WebApi" Version="1.4.1" />'
        updated, changes = replace_versions(text, ITEMS)
        self.assertEqual(updated, '<PackageReference Include="TSQR.Common.WebApi" Version="1.5.0" />')
        self.assertEqual(len(changes), 1)

    def test_package_reference_version_before_include(self):
        text = '<PackageReference Version="1.4.1" Include="TSQR.Common.WebApi" />'
        updated, _ = replace_versions(text, ITEMS)
        self.assertEqual(updated, '<PackageReference Version="1.5.0" Include="TSQR.Common.WebApi" />')

    def test_package_version(self):
        text = '<PackageVersion Include="TSQR.Common" Version="1.3.0" />'
        updated, _ = replace_versions(text, ITEMS)
        self.assertEqual(updated, '<PackageVersion Include="TSQR.Common" Version="1.4.0" />')

    def test_higher_version_is_kept(self):
        text = '<PackageReference Include="TSQR.Common" Version="1.9.0" />'
        updated, changes = replace_versions(text, ITEMS)
        self.assertEqual(updated, text)
        self.assertEqual(changes, [])

    def test_other_packages_are_kept(self):
        text = '<PackageReference Include="Serilog" Version="1.0.0" />'
        updated, changes = replace_versions(text, ITEMS)
        self.assertEqual(updated, text)
        self.assertEqual(changes, [])

    def test_similar_id_is_kept(self):
        text = '<PackageReference Include="TSQR.Common.Other" Version="1.0.0" />'
        updated, _ = replace_versions(text, ITEMS)
        self.assertEqual(updated, text)


if __name__ == "__main__":
    unittest.main()
