"""Tests for validate_feeds.py. Run: python3 -m unittest discover -s scripts"""

from __future__ import annotations

import base64
import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import validate_feeds  # noqa: E402

SIGNATURE = base64.b64encode(bytes(64)).decode()
BASE = "https://github.com/Novamind-Labs-Ltd/Novie_Downloads/releases/download"


def item(env: str = "uat", version: str = "1.0.1", windows: bool = False, **overrides: str) -> str:
    fields = {
        "channel": env,
        "hardware": "x64" if windows else "arm64",
        "url": (
            f"{BASE}/{env}-windows-v{version}/Novie-{version}-x64-setup.exe"
            if windows
            else f"{BASE}/{env}-v{version}/Novie-{version}-arm64.dmg"
        ),
        "length": "123",
        "signature": SIGNATURE,
        "os": ' sparkle:os="windows"' if windows else "",
    }
    fields.update(overrides)
    return f"""
    <item>
      <title>Novie {version}</title>
      <pubDate>Mon, 14 Dec 2026 23:27:49 GMT</pubDate>
      <sparkle:channel>{fields['channel']}</sparkle:channel>
      <sparkle:version>{version}</sparkle:version>
      <sparkle:shortVersionString>{version}</sparkle:shortVersionString>
      <sparkle:hardwareRequirements>{fields['hardware']}</sparkle:hardwareRequirements>
      <enclosure url="{fields['url']}" length="{fields['length']}" type="application/octet-stream"{fields['os']} sparkle:edSignature="{fields['signature']}" />
    </item>"""


def feed(*items: str) -> str:
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f'<rss xmlns:sparkle="{validate_feeds.SPARKLE_NS}" version="2.0"><channel>'
        "<title>Novie</title>" + "".join(items) + "</channel></rss>"
    )


class ValidateFeedsTest(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "uat").mkdir()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def write(self, name: str, content: str) -> None:
        (self.root / "uat" / name).write_text(content)

    def errors(self) -> list[str]:
        return validate_feeds.validate_repository(self.root)

    def assertOneError(self, fragment: str) -> None:
        errors = self.errors()
        self.assertEqual(len(errors), 1, errors)
        self.assertIn(fragment, errors[0])

    def test_valid_macos_and_windows_feeds_pass(self) -> None:
        self.write("appcast.xml", feed(item(version="1.0.2"), item(version="1.0.1")))
        self.write("windows-appcast.xml", feed(item(version="1.0.2", windows=True)))
        self.assertEqual(self.errors(), [])

    def test_invalid_xml(self) -> None:
        self.write("appcast.xml", feed(item()).replace("</channel>", ""))
        self.assertOneError("not valid XML")

    def test_more_than_twenty_items(self) -> None:
        self.write("appcast.xml", feed(*(item(version=f"1.0.{n}") for n in range(21))))
        self.assertOneError("has 21 items, at most 20")

    def test_duplicate_version(self) -> None:
        self.write("appcast.xml", feed(item(), item()))
        self.assertOneError("version 1.0.1 already appears in item 1")

    def test_wrong_channel(self) -> None:
        self.write("appcast.xml", feed(item(channel="dev")))
        self.assertOneError("sparkle:channel is 'dev', expected 'uat'")

    def test_missing_field(self) -> None:
        self.write("appcast.xml", feed(item().replace("<pubDate>Mon, 14 Dec 2026 23:27:49 GMT</pubDate>", "")))
        self.assertOneError("missing <pubDate>")

    def test_foreign_url(self) -> None:
        self.write("appcast.xml", feed(item(url="https://example.com/Novie.dmg")))
        self.assertOneError("is not a release asset of this repository")

    def test_tag_does_not_match_version(self) -> None:
        self.write("appcast.xml", feed(item(url=f"{BASE}/uat-v1.0.9/Novie.dmg")))
        self.assertOneError("expected 'uat-v1.0.1'")

    def test_macos_url_in_windows_feed(self) -> None:
        self.write("windows-appcast.xml", feed(item(windows=True, url=f"{BASE}/uat-v1.0.1/Novie.exe")))
        self.assertOneError("expected 'uat-windows-v1.0.1'")

    def test_bad_signature(self) -> None:
        self.write("appcast.xml", feed(item(signature="not-a-signature")))
        self.assertOneError("edSignature is not base64")

    def test_short_signature(self) -> None:
        self.write("appcast.xml", feed(item(signature=base64.b64encode(bytes(32)).decode())))
        self.assertOneError("edSignature is not base64")

    def test_bad_length(self) -> None:
        self.write("appcast.xml", feed(item(length="0")))
        self.assertOneError("length '0' is not a positive integer")

    def test_windows_feed_needs_os_and_x64(self) -> None:
        self.write("windows-appcast.xml", feed(item(windows=True, os="", hardware="arm64")))
        errors = self.errors()
        self.assertEqual(len(errors), 2, errors)
        self.assertTrue(any("expected 'x64'" in e for e in errors))
        self.assertTrue(any("expected 'windows'" in e for e in errors))

    def test_no_feeds(self) -> None:
        self.assertOneError("no feeds found")

    def extension(self, content: bytes, recorded: str | None = None) -> None:
        self.write("appcast.xml", feed(item()))
        folder = self.root / "uat" / "browser-extensions" / "x" / "0.1.0"
        folder.mkdir(parents=True)
        (folder / "x.zip").write_bytes(content)
        if recorded is not None:
            (folder / "x.zip.sha256").write_text(f"{recorded}  x.zip\n")

    def test_extension_hash_matches(self) -> None:
        self.extension(b"zip", hashlib.sha256(b"zip").hexdigest())
        self.assertEqual(self.errors(), [])

    def test_extension_hash_mismatch(self) -> None:
        self.extension(b"zip", hashlib.sha256(b"other").hexdigest())
        self.assertOneError("hash does not match x.zip")

    def test_extension_without_hash(self) -> None:
        self.extension(b"zip")
        self.assertOneError("has no .sha256 file")


if __name__ == "__main__":
    unittest.main()
