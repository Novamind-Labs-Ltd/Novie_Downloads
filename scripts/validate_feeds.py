#!/usr/bin/env python3
"""Validate the Sparkle update feeds and browser extension hashes in this repository.

Usage: python3 scripts/validate_feeds.py [--github] [repository root]

Exits 1 and prints one line per problem when anything is wrong. Standard library only.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SPARKLE_NS = "http://www.andymatuschak.org/xml-namespaces/sparkle"
S = "{%s}" % SPARKLE_NS
ENVIRONMENTS = ("dev", "uat", "prod")
MAX_ITEMS = 20
SIGNATURE_BYTES = 64
RELEASE_URL = re.compile(
    r"^https://github\.com/Novamind-Labs-Ltd/Novie_Downloads/releases/download/"
    r"(?P<tag>[^/]+)/(?P<file>[^/?#]+)$"
)
FEEDS = {
    # file name: (platform, hardware, tag pattern)
    "appcast.xml": ("macOS", "arm64", "{env}-v{version}"),
    "windows-appcast.xml": ("Windows", "x64", "{env}-windows-v{version}"),
}
REQUIRED_ITEM_FIELDS = (
    "pubDate",
    S + "version",
    S + "shortVersionString",
    S + "hardwareRequirements",
)
SHA256_LINE = re.compile(r"^(?P<hash>[0-9a-f]{64})\s+\*?(?P<name>\S+)\s*$")


def _text(item: ET.Element, tag: str) -> str:
    node = item.find(tag)
    return (node.text or "").strip() if node is not None else ""


def validate_feed(path: Path, env: str, file_name: str) -> list[str]:
    platform, hardware, tag_pattern = FEEDS[file_name]
    errors: list[str] = []
    where = path.as_posix()

    try:
        raw = path.read_bytes()
        root = ET.fromstring(raw)
    except (OSError, ET.ParseError) as exc:
        return [f"{where}: not valid XML ({exc})"]

    if root.tag != "rss":
        errors.append(f"{where}: root element is <{root.tag}>, expected <rss>")
    if SPARKLE_NS.encode() not in raw:
        errors.append(f"{where}: does not declare the Sparkle namespace {SPARKLE_NS}")

    channel = root.find("channel")
    if channel is None:
        return errors + [f"{where}: has no <channel>"]

    items = channel.findall("item")
    if len(items) > MAX_ITEMS:
        errors.append(f"{where}: has {len(items)} items, at most {MAX_ITEMS} are allowed")

    seen_versions: dict[str, int] = {}
    for index, item in enumerate(items, start=1):
        version = _text(item, S + "version")
        label = f"{where}: item {index}" + (f" ({version})" if version else "")

        for field in REQUIRED_ITEM_FIELDS:
            if not _text(item, field):
                errors.append(f"{label}: missing <{field.replace(S, 'sparkle:')}>")

        if version:
            if version in seen_versions:
                errors.append(
                    f"{label}: version {version} already appears in item {seen_versions[version]}"
                )
            else:
                seen_versions[version] = index

        item_channel = _text(item, S + "channel")
        if item_channel != env:
            errors.append(f"{label}: sparkle:channel is '{item_channel}', expected '{env}'")

        item_hardware = _text(item, S + "hardwareRequirements")
        if item_hardware and item_hardware != hardware:
            errors.append(
                f"{label}: hardwareRequirements is '{item_hardware}', "
                f"expected '{hardware}' in a {platform} feed"
            )

        enclosures = item.findall("enclosure")
        if len(enclosures) != 1:
            errors.append(f"{label}: has {len(enclosures)} <enclosure> elements, expected 1")
            continue
        enclosure = enclosures[0]

        length = enclosure.get("length", "")
        if not (length.isdigit() and int(length) > 0):
            errors.append(f"{label}: enclosure length '{length}' is not a positive integer")

        signature = enclosure.get(S + "edSignature", "")
        try:
            decoded = base64.b64decode(signature, validate=True)
        except (binascii.Error, ValueError):
            decoded = b""
        if len(decoded) != SIGNATURE_BYTES:
            errors.append(
                f"{label}: sparkle:edSignature is not base64 of a {SIGNATURE_BYTES}-byte Ed25519 signature"
            )

        os_value = enclosure.get(S + "os")
        if platform == "Windows" and os_value != "windows":
            errors.append(f"{label}: enclosure sparkle:os is '{os_value}', expected 'windows'")
        if platform == "macOS" and os_value not in (None, "macos"):
            errors.append(f"{label}: enclosure sparkle:os is '{os_value}' in a macOS feed")

        url = enclosure.get("url", "")
        match = RELEASE_URL.match(url)
        if not match:
            errors.append(f"{label}: enclosure url '{url}' is not a release asset of this repository")
        elif version:
            expected_tag = tag_pattern.format(env=env, version=version)
            if match.group("tag") != expected_tag:
                errors.append(
                    f"{label}: enclosure url uses release tag '{match.group('tag')}', "
                    f"expected '{expected_tag}'"
                )

    return errors


def validate_extension_hashes(root: Path) -> list[str]:
    errors: list[str] = []
    for hash_file in sorted(root.glob("*/browser-extensions/**/*.sha256")):
        where = hash_file.relative_to(root).as_posix()
        lines = [line for line in hash_file.read_text().splitlines() if line.strip()]
        match = SHA256_LINE.match(lines[0]) if len(lines) == 1 else None
        if not match:
            errors.append(f"{where}: expected one line '<sha256>  <file name>'")
            continue
        target = hash_file.parent / match.group("name")
        if hash_file.name != match.group("name") + ".sha256":
            errors.append(f"{where}: names '{match.group('name')}', expected '{hash_file.name[:-7]}'")
        if not target.is_file():
            errors.append(f"{where}: '{match.group('name')}' does not exist")
            continue
        actual = hashlib.sha256(target.read_bytes()).hexdigest()
        if actual != match.group("hash"):
            errors.append(f"{where}: hash does not match {target.name} (actual {actual})")

    for package in sorted(root.glob("*/browser-extensions/**/*.zip")):
        if not package.with_name(package.name + ".sha256").is_file():
            errors.append(f"{package.relative_to(root).as_posix()}: has no .sha256 file")
    return errors


def validate_repository(root: Path) -> list[str]:
    errors: list[str] = []
    found = 0
    for env in ENVIRONMENTS:
        for file_name in FEEDS:
            path = root / env / file_name
            if path.is_file():
                found += 1
                errors.extend(
                    e.replace(path.as_posix(), f"{env}/{file_name}")
                    for e in validate_feed(path, env, file_name)
                )
    if found == 0:
        errors.append(f"{root}: no feeds found under {', '.join(ENVIRONMENTS)}")
    errors.extend(validate_extension_hashes(root))
    return errors


def main(argv: list[str]) -> int:
    github = "--github" in argv
    paths = [a for a in argv[1:] if a != "--github"]
    root = Path(paths[0]) if paths else Path(__file__).resolve().parent.parent
    errors = validate_repository(root)
    for error in errors:
        print(f"::error::{error}" if github else error)
    if errors:
        print(f"{len(errors)} problem(s) found.", file=sys.stderr)
        return 1
    print("All feeds and extension hashes are valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
