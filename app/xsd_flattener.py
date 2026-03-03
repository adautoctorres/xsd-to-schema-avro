from __future__ import annotations

from copy import deepcopy
from pathlib import Path

from lxml import etree

from .utils import NS_XS, parse_xml_file
from .xsd_analysis import analyze_xsd, discover_schema_chain


def flatten_xsd(root_xsd: Path, output_file: Path) -> None:
    chain = discover_schema_chain(root_xsd)
    if not chain:
        raise ValueError(f"Nenhuma dependência encontrada para: {root_xsd}")

    root_tree = parse_xml_file(root_xsd)
    root_schema = root_tree.getroot()

    merged_schema = etree.Element(root_schema.tag, nsmap=root_schema.nsmap)
    for key, value in root_schema.attrib.items():
        merged_schema.attrib[key] = value

    seen_import_locations: set[str] = set()

    for xsd_path in chain:
        tree = parse_xml_file(xsd_path)
        schema = tree.getroot()
        meta = analyze_xsd(xsd_path)

        for imp in schema.findall(f"{NS_XS}import"):
            location = imp.attrib.get("schemaLocation")
            if not location:
                continue
            abs_location = str((xsd_path.parent / location).resolve())
            if abs_location in seen_import_locations:
                continue
            seen_import_locations.add(abs_location)

            new_import = deepcopy(imp)
            new_import.attrib["schemaLocation"] = abs_location
            merged_schema.append(new_import)

        for child in schema:
            if not isinstance(child.tag, str):
                continue
            if child.tag in {f"{NS_XS}include", f"{NS_XS}import"}:
                continue
            if child.tag == f"{NS_XS}annotation":
                continue
            if meta.path.resolve() != root_xsd.resolve() and child.tag == f"{NS_XS}element":
                if child.attrib.get("name") in {
                    element.attrib.get("name")
                    for element in merged_schema.findall(f"{NS_XS}element")
                }:
                    continue
            merged_schema.append(deepcopy(child))

    output_file.parent.mkdir(parents=True, exist_ok=True)
    xml_bytes = etree.tostring(
        merged_schema,
        xml_declaration=True,
        encoding="UTF-8",
        pretty_print=True,
    )
    output_file.write_bytes(xml_bytes)
