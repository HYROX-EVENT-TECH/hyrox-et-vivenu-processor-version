"""Tests for check_version_csv.py (standard library unittest)."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from check_version_csv import problems  # noqa: E402

URL = "https://example.com/releases/latest"


def release_output(version, download_url=None):
    """The bytes the release jobs write, with the same printf formats:
    'min_version,%s\\n' and 'min_version,%s\\ndownload_url,%s\\n'."""
    if download_url is None:
        return ("min_version,%s\n" % version).encode()
    return ("min_version,%s\ndownload_url,%s\n" % (version, download_url)).encode()


class Accepts(unittest.TestCase):
    def test_release_output(self):
        for version in ("0.0.0", "1.12.0", "3.4.0", "5.1.15", "10.20.30"):
            self.assertEqual(problems(release_output(version)), [], version)

    def test_release_output_with_download_url(self):
        self.assertEqual(problems(release_output("5.1.16", URL), URL), [])

    def test_blank_minimum_switches_the_gate_off(self):
        # The apps read an empty min_version as "no minimum": the emergency
        # switch. A required check must never block that change.
        self.assertEqual(problems(b"min_version,\n"), [])
        self.assertEqual(problems(b"min_version,\ndownload_url,%s\n" % URL.encode(), URL), [])


class Rejects(unittest.TestCase):
    def assertRejected(self, data, download_url=None):
        self.assertNotEqual(problems(data, download_url), [], data)

    def test_versions_that_are_not_plain_x_y_z(self):
        for version in ("1.2", "1.2.3.4", "v1.2.3", "01.2.3", "1.02.3",
                        "1.2.3-rc1", "1.2.3+build", " 1.2.3", "1.2.3 ", "a.b.c"):
            self.assertRejected(release_output(version))

    def test_line_endings_and_bytes(self):
        self.assertRejected(b"min_version,1.2.3\r\n")
        self.assertRejected(b"min_version,1.2.3")
        self.assertRejected(b"\xef\xbb\xbfmin_version,1.2.3\n")
        self.assertRejected(b"min_version,1.2.\xff\n")

    def test_extra_or_missing_lines_and_columns(self):
        self.assertRejected(b"")
        self.assertRejected(b"\n")
        self.assertRejected(b"min_version,1.2.3\n\n")
        self.assertRejected(b"min_version,1.2.3\nother,1\n")
        self.assertRejected(b"min_version,1.2.3,extra\n")
        self.assertRejected(b"min_version\n")
        self.assertRejected(b"min_version, \n")
        self.assertRejected(b"min_version,\r\n")
        self.assertRejected(b"min_version,")
        self.assertRejected(b"Min_Version,1.2.3\n")
        self.assertRejected(b"version,1.2.3\n")

    def test_download_url_row(self):
        self.assertRejected(release_output("1.2.3"), URL)               # missing
        self.assertRejected(release_output("1.2.3", URL))                # not expected
        self.assertRejected(release_output("1.2.3", URL + "x"), URL)     # other URL
        self.assertRejected(b"download_url,%s\nmin_version,1.2.3\n" % URL.encode(), URL)


if __name__ == "__main__":
    unittest.main()
