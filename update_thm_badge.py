"""Refresh the public TryHackMe badge without replacing it on fetch errors."""

from html import unescape
from pathlib import Path
import re

import requests


BADGE_PAGE = "https://tryhackme.com/badge/t/d156971553e4766ceca608dc9137ec0957e5fec784941be6563688345ff39730b2a7fb4d5817b5ab67665fb01d5efce7?theme=dark"
OUTPUT = Path("assets/components/thm-badge.png")


def main():
    session = requests.Session()
    session.headers["User-Agent"] = "Mozilla/5.0 (compatible; profile-badge-refresh/1.0)"
    response = session.get(BADGE_PAGE, timeout=20)
    response.raise_for_status()
    urls = re.findall(r"https://cdn-images\.tryhackme\.com/[^\s\"'<>]+?\.png", unescape(response.text))
    if not urls:
        raise RuntimeError("TryHackMe did not provide a badge image URL")
    image = session.get(urls[0], timeout=20)
    image.raise_for_status()
    if not image.content.startswith(b"\x89PNG\r\n\x1a\n"):
        raise RuntimeError("TryHackMe response was not a PNG image")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_bytes(image.content)
    print(f"Updated {OUTPUT} ({len(image.content)} bytes)")


if __name__ == "__main__":
    try:
        main()
    except (requests.RequestException, RuntimeError) as exc:
        print(f"Badge refresh skipped; keeping the last verified image: {exc}")
