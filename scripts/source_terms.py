"""Deterministically extract LGAM source terms without executing source code."""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import quote

from lxml import html


GDS_URL = "https://architecture.cddo.cabinetoffice.gov.uk/gds-local/index.html"
LGTS_BASE = "https://github.com/chris-page-gov/lg-transparency-spend/blob/2bada8b63e5f4abaf8610e3544000bf19118ae0c/"
EXPECTED_GDS = {"layer": 9, "subdomain": 5, "term": 86}
EXPECTED_LGTS = {"layer": 7, "node": 70, "app-type": 100}


def _row(identifier: str, label: str, description: str, parent_id: str | None,
         kind: str, source_url: str) -> dict:
    if not identifier or not label or not source_url:
        raise ValueError("extracted rows require an id, label and source URL")
    return {"id": identifier, "label": label, "description": description,
            "parent_id": parent_id, "kind": kind, "source_url": source_url}


def _check(rows: list[dict], expected: dict[str, int]) -> list[dict]:
    counts = {kind: sum(row["kind"] == kind for row in rows) for kind in expected}
    if counts != expected:
        raise ValueError(f"source identity/count mismatch: expected {expected}, got {counts}")
    ids = [row["id"] for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate source identity")
    known = set(ids)
    if any(row["parent_id"] is not None and row["parent_id"] not in known for row in rows):
        raise ValueError("source term has an unknown parent")
    if any(not row["label"].strip() for row in rows):
        raise ValueError("empty source label")
    return rows


def _slug(label: str) -> str:
    value = label.casefold().replace("&", " and ").replace("/", " ")
    value = re.sub(r"[^a-z0-9]+", "-", value).strip("-")
    if not value:
        raise ValueError(f"cannot derive stable slug from {label!r}")
    return value


def extract_gds_lgam(path: str | Path) -> list[dict]:
    """Extract the pinned GDS LGAM page's 9 layers, subdomains and leaf terms."""
    # Parse pinned bytes as data; external entities and network lookups are
    # disabled even if a future snapshot contains hostile markup.
    document = html.fromstring(Path(path).read_bytes(), parser=html.HTMLParser(no_network=True))
    # Use the explicit model section class rather than a presentation marker.
    layers = document.xpath('//section[contains(concat(" ",normalize-space(@class)," ")," lgam-layer ")]')
    if len(layers) != EXPECTED_GDS["layer"]:
        raise ValueError(f"expected 9 GDS layer sections, found {len(layers)}")
    rows: list[dict] = []
    for section in layers:
        section_id = section.get("id", "")
        heading = section.xpath('./h3[1]')
        if not section_id or len(heading) != 1:
            raise ValueError("unexpected GDS layer structure")
        layer_id = f"layer/{section_id}"
        desc_node = section.xpath('./p[1]')
        description = " ".join(desc_node[0].text_content().split()) if desc_node else ""
        rows.append(_row(layer_id, " ".join(heading[0].text_content().split()), description,
                         None, "layer", f"{GDS_URL}#{quote(section_id)}"))
        subdomains = section.xpath('./details[contains(concat(" ",normalize-space(@class)," ")," lgam-subdomain ")]')
        if subdomains:
            for subdomain in subdomains:
                sub_id = subdomain.get("id", "")
                title_nodes = subdomain.xpath('./summary//*[contains(concat(" ",normalize-space(@class)," ")," lgam-subdomain__title ")]')
                if not sub_id or len(title_nodes) != 1:
                    raise ValueError("unexpected GDS subdomain structure")
                parent_id = f"subdomain/{section_id}/{sub_id}"
                paras = subdomain.xpath('./div[contains(concat(" ",normalize-space(@class)," ")," lgam-subdomain__content ")]/p[1]')
                desc = " ".join(paras[0].text_content().split()) if paras else ""
                rows.append(_row(parent_id, " ".join(title_nodes[0].text_content().split()), desc,
                                 layer_id, "subdomain", f"{GDS_URL}#{quote(sub_id)}"))
                items = subdomain.xpath('.//ul[contains(concat(" ",normalize-space(@class)," ")," lgam-subdomain__grid ")]/li[contains(concat(" ",normalize-space(@class)," ")," lgam-subdomain__card ")]')
                _gds_terms(rows, items, section_id, parent_id, sub_id)
        else:
            items = section.xpath('./ul[contains(concat(" ",normalize-space(@class)," ")," lgam-grid ")]/li[contains(concat(" ",normalize-space(@class)," ")," lgam-item ")]')
            _gds_terms(rows, items, section_id, layer_id, None)
    return _check(rows, EXPECTED_GDS)


def _gds_terms(rows: list[dict], items: list, section_id: str, parent_id: str,
               sub_id: str | None) -> None:
    for item in items:
        details = item.xpath('./details[1]')
        labels = details[0].xpath('./summary//span[contains(concat(" ",normalize-space(@class)," ")," govuk-details__summary-text ")]') if details else []
        descriptions = details[0].xpath('./div[contains(concat(" ",normalize-space(@class)," ")," govuk-details__text ")]/p[1]') if details else []
        if len(labels) != 1 or len(descriptions) != 1:
            raise ValueError("unexpected GDS leaf structure")
        label = " ".join(labels[0].text_content().split())
        slug = _slug(label)
        identifier = f"term/{section_id}/{sub_id + '/' if sub_id else ''}{slug}"
        description = " ".join(descriptions[0].text_content().split())
        rows.append(_row(identifier, label, description, parent_id, "term",
                         f"{GDS_URL}#{quote(sub_id or section_id)}"))


def _php_literal_array(source: str, variable: str) -> str:
    match = re.search(rf"\${re.escape(variable)}\s*=\s*\[(.*?)\n\];", source, re.S)
    if not match:
        raise ValueError(f"could not locate static ${variable} literal")
    return match.group(1)


def _parse_layers(source: str) -> list[tuple[str, str, str, list[str]]]:
    literal = _php_literal_array(source, "LAYERS")
    pattern = re.compile(r"'([^']+)'\s*=>\s*\[\s*'title'\s*=>\s*'([^']*)',\s*'colour'\s*=>\s*'#[0-9A-Fa-f]{6}',\s*'desc'\s*=>\s*'([^']*)',\s*'nodes'\s*=>\s*\[(.*?)\]\s*,?\s*\]", re.S)
    parsed = []
    for match in pattern.finditer(literal):
        keys = re.findall(r"'([^']*)'", match.group(4))
        residue = re.sub(r"'[^']*'|[\s,]", "", match.group(4))
        if residue:
            raise ValueError("unsafe/unrecognised syntax in PHP layer node list")
        parsed.append((match.group(1), match.group(2), match.group(3), keys))
    residue = pattern.sub("", literal)
    residue = re.sub(r"[\s,]", "", residue)
    if residue:
        raise ValueError("unsafe/unrecognised syntax in PHP layer literal")
    if len(parsed) != 7:
        raise ValueError(f"expected 7 static PHP layers, found {len(parsed)}")
    return parsed


def _parse_node_labels(source: str) -> dict[str, str]:
    literal = _php_literal_array(source, "NODE_LABELS")
    # The pinned source has one double-quoted label (Children's Social Care).
    # Validate entries with a small literal-only scanner, accepting either quote.
    entry = re.compile(r"\s*'([^']+)'\s*=>\s*(['\"])((?:\\.|(?!\2).)*?)\2\s*,?", re.S)
    parsed: list[tuple[str, str]] = []
    pos = 0
    while pos < len(literal):
        if literal[pos:].strip() == "":
            break
        match = entry.match(literal, pos)
        if not match:
            raise ValueError("unsafe/unrecognised syntax in PHP node label map")
        parsed.append((match.group(1), match.group(3).replace("\\'", "'").replace('\\"', '"').replace("\\\\", "\\")))
        pos = match.end()
    matches = parsed
    if not parsed and literal.strip():
        raise ValueError("unsafe/unrecognised syntax in PHP node label map")
    return dict(matches)


def _sql_rows(path: str | Path) -> list[dict]:
    source = Path(path).read_text(encoding="utf-8")
    matches = re.findall(r"INSERT INTO `ct_lgam_app_types`\s*\([^;]*?\) VALUES \((.*?)\);", source, re.I)
    rows = []
    for values in matches:
        fields = []
        position = 0
        value_pattern = re.compile(r"\s*'((?:''|[^'])*)'\s*(,|$)")
        while position < len(values):
            field_match = value_pattern.match(values, position)
            if not field_match:
                raise ValueError("unsafe or unexpected SQL seed row")
            fields.append(field_match.group(1).replace("''", "'"))
            position = field_match.end()
            if field_match.group(2) == "$":
                break
        if len(fields) != 7:
            raise ValueError("unsafe or unexpected SQL seed row")
        rows.append({"id": fields[0], "node_id": fields[1], "slug": fields[2],
                     "label": fields[3], "description": fields[4]})
    if len(rows) != 100 or len({row["id"] for row in rows}) != 100:
        raise ValueError(f"expected 100 unique SQL app type rows, found {len(rows)}")
    return rows


def extract_lgts(php_path: str | Path, sql_path: str | Path) -> list[dict]:
    """Statically parse the PHP literal taxonomy and SQL seed; never execute PHP/SQL."""
    source = Path(php_path).read_text(encoding="utf-8")
    layers = _parse_layers(source)
    labels = _parse_node_labels(source)
    rows: list[dict] = []
    node_parent: dict[str, str] = {}
    for key, title, description, nodes in layers:
        layer_id = f"layer/{key}"
        rows.append(_row(layer_id, title, description, None, "layer", LGTS_BASE + "contracts/lgam_classify.php"))
        for node in nodes:
            if node in node_parent:
                raise ValueError(f"node appears in multiple layers: {node}")
            node_parent[node] = layer_id
            rows.append(_row(f"node/{node}", labels.get(node, node), "", layer_id, "node",
                             LGTS_BASE + "contracts/lgam_classify.php"))
    app_types = _sql_rows(sql_path)
    for item in app_types:
        if item["node_id"] not in node_parent:
            raise ValueError(f"SQL app type references unknown node: {item['node_id']}")
        rows.append(_row(f"app-type/{item['node_id']}/{item['slug']}", item["label"], item["description"],
                         f"node/{item['node_id']}", "app-type",
                         LGTS_BASE + "db/seed/ct_lgam_app_types.sql"))
    return _check(rows, EXPECTED_LGTS)
