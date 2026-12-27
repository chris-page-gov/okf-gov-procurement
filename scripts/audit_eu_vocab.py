#!/usr/bin/env python3
"""Capture and check EU eProcurement vocabulary catalogue metadata.

Capture reads public catalogue pages; it never downloads vocabulary terms.
The ordinary check is offline and reconciles the captured catalogue with the
candidate inventory. A missing asset licence remains unresolved.
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlparse
from urllib.request import build_opener, HTTPRedirectHandler, Request

from lxml import html


ROOT = Path(__file__).resolve().parents[1]
CATALOGUE_URL = "https://op.europa.eu/en/web/eu-vocabularies/e-procurement/tables"
OUTPUT = ROOT / "docs/research/eu-eprocurement-catalogue.json"
DATASET_PREFIX = "http://publications.europa.eu/resource/dataset/"


class OfficialRedirects(HTTPRedirectHandler):
    def redirect_request(self, request, fp, code, msg, headers, newurl):
        parsed = urlparse(newurl)
        if parsed.scheme != "https" or parsed.hostname != "op.europa.eu":
            raise ValueError(f"refusing non-Publications Office redirect: {newurl}")
        return super().redirect_request(request, fp, code, msg, headers, newurl)


def get(url: str) -> bytes:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname != "op.europa.eu":
        raise ValueError(f"refusing non-Publications Office URL: {url}")
    request = Request(url, headers={"User-Agent": "okf-gov-procurement-research/0.1 (catalogue metadata only)"})
    with build_opener(OfficialRedirects()).open(request, timeout=25) as response:
        data = response.read(2_000_001)
        if len(data) > 2_000_000:
            raise ValueError(f"unexpectedly large catalogue page: {url}")
        return data


def normalise(value: str) -> str:
    return " ".join(unescape(value).split())


def index_rows(data: bytes) -> list[dict]:
    document = html.fromstring(data)
    rows = []
    for anchor in document.xpath('//a[contains(@href, "resource?uri=")]'):
        href = anchor.get("href", "")
        uri = parse_qs(urlparse(href).query).get("uri", [""])[0]
        if not uri.startswith(DATASET_PREFIX):
            continue
        name = normalise(" ".join(anchor.itertext()))
        if not name:
            raise ValueError(f"unnamed catalogue entry: {href}")
        canonical_href = href.replace("/web/eu-vocabularies/", "/en/web/eu-vocabularies/", 1)
        asset_url = urljoin(CATALOGUE_URL, canonical_href)
        parsed = urlparse(asset_url)
        if parsed.scheme != "https" or parsed.hostname != "op.europa.eu" or not parsed.path.startswith("/en/web/eu-vocabularies/dataset/-/resource"):
            raise ValueError(f"unexpected asset URL in official index: {asset_url}")
        rows.append({"name": name, "dataset_uri": uri, "asset_url": asset_url})
    if len(rows) != 75 or len({row["dataset_uri"] for row in rows}) != 75:
        raise ValueError(f"expected 75 unique official eProcurement entries, found {len(rows)}")
    return rows


def asset_metadata(row: dict) -> dict:
    data = get(row["asset_url"])
    document = html.fromstring(data)
    properties = {}
    for item in document.xpath('//div[contains(@class, "eu-vocabularies-property")]'):
        labels = item.xpath('./div[contains(@class, "eu-vocabularies-property-label")]')
        values = item.xpath('./div[contains(@class, "eu-vocabularies-property-value")]')
        if len(labels) != 1 or len(values) != 1:
            continue
        label = normalise(" ".join(labels[0].itertext())).rstrip(":")
        # The version widget includes JavaScript and earlier releases. Its
        # button text is the displayed current version.
        if label == "Version":
            buttons = values[0].xpath('.//button[@id="dropdownMenuButtonAllVersions"]')
            value = normalise(" ".join(buttons[0].itertext())) if buttons else normalise(" ".join(values[0].xpath("./text()")))
        else:
            value = normalise(" ".join(values[0].itertext()))
        if label:
            properties[label] = value
    if properties.get("Dataset URI") != row["dataset_uri"]:
        raise ValueError(f"asset URI mismatch for {row['dataset_uri']}")
    return {**row,
            "dataset_type": properties.get("Dataset type", ""),
            "version": properties.get("Version", ""),
            "author": properties.get("Author", ""),
            "publisher": properties.get("Publisher", ""),
            "asset_licence_display": properties.get("License", ""),
            "asset_html_sha256": sha256(data).hexdigest()}


def capture() -> None:
    data = get(CATALOGUE_URL)
    rows = index_rows(data)
    with ThreadPoolExecutor(max_workers=2) as pool:
        assets = list(pool.map(asset_metadata, rows))
    output = {
        "schema": "urn:okf-gov-procurement:eu-eprocurement-catalogue:0.1",
        "observed_on": date.today().isoformat(),
        "index_url": CATALOGUE_URL,
        "index_html_sha256": sha256(data).hexdigest(),
        "scope": "All 75 dataset links on the official eProcurement tables index; metadata only, no term lists.",
        "rights_note": "An empty asset_licence_display is not permission to redistribute the asset. Review the Publications Office and asset notices before any term import.",
        "assets": assets,
    }
    OUTPUT.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"captured {len(assets)} official asset metadata records; {sum(bool(a['asset_licence_display']) for a in assets)} display a licence")


def check() -> None:
    data = json.loads(OUTPUT.read_text(encoding="utf-8"))
    rows = data["assets"]
    if len(rows) != 75 or len({r["dataset_uri"] for r in rows}) != 75:
        raise ValueError("captured catalogue must have 75 unique dataset URIs")
    for row in rows:
        if not row["dataset_uri"].startswith(DATASET_PREFIX):
            raise ValueError("unexpected dataset URI")
        if not row["asset_url"].startswith("https://op.europa.eu/"):
            raise ValueError("unexpected asset URL")
        if len(row["asset_html_sha256"]) != 64:
            raise ValueError("missing asset page digest")
    register = json.loads((ROOT / "docs/research/vocabulary-register.json").read_text(encoding="utf-8"))
    represented = [row for row in register["records"] if row.get("eu_dataset_uri")]
    indexed = {row["eu_dataset_uri"]: row for row in represented}
    if len(represented) != 75 or len(indexed) != 75:
        raise ValueError("register must contain each official EU dataset URI exactly once")
    # The catalogue can include assets also represented by an existing
    # differently sourced inventory entry, but each must be reconciled.
    unrepresented = [row["dataset_uri"] for row in rows
                     if row["dataset_uri"] not in indexed or
                     indexed[row["dataset_uri"]].get("eu_catalogue_asset_url") != row["asset_url"] or
                     indexed[row["dataset_uri"]].get("eu_asset_version") != row["version"]]
    if unrepresented:
        raise ValueError(f"{len(unrepresented)} official eProcurement datasets lack a linked inventory entry: {unrepresented[:5]}")
    print(f"checked {len(rows)} catalogue assets against {len(register['records'])} inventory entries")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--capture", action="store_true", help="Fetch current official catalogue and asset metadata")
    args = parser.parse_args()
    capture() if args.capture else check()
