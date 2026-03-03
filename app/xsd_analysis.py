from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from lxml import etree

from .utils import NS_XS, parse_xml_file


@dataclass
class XsdMeta:
    path: Path
    target_namespace: str | None
    includes: list[Path]
    imports: list[Path]
    global_elements: list[str]


def analyze_xsd(path: Path) -> XsdMeta:
    tree = parse_xml_file(path)
    root = tree.getroot()

    includes: list[Path] = []
    imports: list[Path] = []

    for node in root.findall(f"{NS_XS}include"):
        location = node.attrib.get("schemaLocation")
        if location:
            includes.append((path.parent / location).resolve())

    for node in root.findall(f"{NS_XS}import"):
        location = node.attrib.get("schemaLocation")
        if location:
            imports.append((path.parent / location).resolve())

    global_elements = [
        el.attrib["name"]
        for el in root.findall(f"{NS_XS}element")
        if "name" in el.attrib
    ]

    return XsdMeta(
        path=path.resolve(),
        target_namespace=root.attrib.get("targetNamespace"),
        includes=includes,
        imports=imports,
        global_elements=global_elements,
    )


def discover_schema_chain(root_xsd: Path) -> list[Path]:
    ordered: list[Path] = []
    visited: set[Path] = set()

    def _walk(path: Path) -> None:
        resolved = path.resolve()
        if resolved in visited:
            return
        visited.add(resolved)

        meta = analyze_xsd(resolved)
        for child in meta.includes + meta.imports:
            if child.exists():
                _walk(child)

        ordered.append(resolved)

    _walk(root_xsd)
    return ordered
