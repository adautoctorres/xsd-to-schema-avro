from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from lxml import etree

XML_SCHEMA_NS = "http://www.w3.org/2001/XMLSchema"
NS_XS = "{http://www.w3.org/2001/XMLSchema}"


def local_name(tag: str) -> str:
    if "}" in tag:
        return tag.rsplit("}", 1)[1]
    return tag


def xsd_local_name(qname: str | None) -> str:
    if not qname:
        return ""
    if "}" in qname:
        return qname.rsplit("}", 1)[1]
    if ":" in qname:
        return qname.split(":", 1)[1]
    return qname


def sanitize_name(name: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_]", "_", name)
    if not cleaned:
        return "field"
    if cleaned[0].isdigit():
        cleaned = f"n_{cleaned}"
    return cleaned


def avro_namespace_from_uri(namespace_uri: str | None) -> str:
    if not namespace_uri:
        return "mdfe"

    namespace_uri = re.sub(r"^https?://", "", namespace_uri)
    namespace_uri = namespace_uri.split("/", 1)[0]
    parts = [sanitize_name(part.lower()) for part in namespace_uri.split(".") if part]
    if not parts:
        return "mdfe"
    return ".".join(reversed(parts))


def ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def parse_xml_file(path: Path) -> etree._ElementTree:
    parser = etree.XMLParser(remove_blank_text=True, recover=True)
    return etree.parse(str(path), parser)


def extract_payload_from_proc(xml_path: Path) -> tuple[etree._Element, str | None]:
    tree = parse_xml_file(xml_path)
    root = tree.getroot()

    schema_hint = root.attrib.get("schema")

    if local_name(root.tag) == "proc":
        children = [child for child in root if isinstance(child.tag, str)]
        if not children:
            raise ValueError(f"XML sem payload interno: {xml_path}")
        return children[0], schema_hint

    return root, schema_hint


def normalize_iso_datetime(value: str) -> str:
    compact = re.sub(r"\s+", "", value)
    compact = compact.replace("Z", "+00:00")
    return compact


def as_list(value: Any) -> list[Any]:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]
