"""Check that version.csv has exactly the format the app reads.

    python3 scripts/check_version_csv.py version.csv
    python3 scripts/check_version_csv.py version.csv --download-url URL

The file is one `key,value` line per setting, UTF-8 without a BOM, LF line
endings, a final newline and nothing else:

    min_version,X.Y.Z     (or "min_version," with nothing after the comma)
    download_url,URL      (only when --download-url is given, and only that URL)

X.Y.Z is three plain numbers without leading zeros: no "v", no pre-release or
build suffix. An empty min_version is allowed on purpose: the apps read it as
"no minimum", the documented way to switch the force-upgrade check off in an
emergency, and this check must never block that change. Standard library only.
Exits 1 with one line per problem.
"""

import argparse
import re
import sys

SEMVER = re.compile(r"(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)")


def problems(data, download_url=None):
    """Every way `data` (the file's bytes) differs from the expected format."""
    found = []
    if data.startswith(b"\xef\xbb\xbf"):
        found.append("starts with a byte order mark")
    if b"\r" in data:
        found.append("has CR characters: line endings must be LF only")
    if not data.endswith(b"\n"):
        found.append("does not end with a newline")
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError:
        return found + ["is not UTF-8"]

    lines = text.replace("\r", "").split("\n")
    if lines and lines[-1] == "":
        lines.pop()  # the final newline
    expected = [("min_version", None)]
    if download_url is not None:
        expected.append(("download_url", download_url))
    if len(lines) != len(expected):
        found.append("has %d line(s), expected exactly %d" % (len(lines), len(expected)))

    for number, (line, (key, value)) in enumerate(zip(lines, expected), 1):
        fields = line.split(",")
        if len(fields) != 2:
            found.append("line %d: expected 2 comma-separated fields, got %d" % (number, len(fields)))
            continue
        if fields[0] != key:
            found.append("line %d: expected key %r, got %r" % (number, key, fields[0]))
        if value is None:
            # Empty is the documented "no minimum" switch; anything else is X.Y.Z.
            if fields[1] != "" and not SEMVER.fullmatch(fields[1]):
                found.append("line %d: %r is not a plain X.Y.Z version (or empty)" % (number, fields[1]))
        elif fields[1] != value:
            found.append("line %d: %s must be %s" % (number, key, value))
    return found


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("path")
    parser.add_argument("--download-url", default=None)
    args = parser.parse_args(argv)
    with open(args.path, "rb") as fh:
        data = fh.read()
    found = problems(data, args.download_url)
    for problem in found:
        print("%s: %s" % (args.path, problem))
    if not found:
        print("%s: ok" % args.path)
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
