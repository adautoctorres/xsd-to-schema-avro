from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

from fastavro import parse_schema, writer
from lxml import etree
from xmlschema import XMLSchema

from .avro_generator import generate_avro_schema
from .utils import ensure_dir, extract_payload_from_proc, local_name
from .xml_to_avro import convert_record_to_avro, decode_xml_to_python
from .xsd_flattener import flatten_xsd


@dataclass
class PipelineConfig:
    xsd_dir: Path
    xml_dir: Path
    schemas_dir: Path
    output_dir: Path
    codec: str = "deflate"


@dataclass
class ProcessResult:
    xml_file: Path
    root_element: str
    schema_used: Path
    avro_schema: Path
    avro_output: Path


def _normalize_payload_datetime_values(payload_element: etree._Element) -> None:
    datetime_tags = {
        "dhConexao",
        "dhEvento",
        "dhPass",
        "dhRegEvento",
        "dhEmi",
        "dhIniViagem",
    }

    for node in payload_element.iter():
        if not isinstance(node.tag, str) or node.text is None:
            continue
        node.text = node.text.strip()
        tag = local_name(node.tag)
        if tag in datetime_tags:
            node.text = re.sub(r"\s+", "", node.text)


def _resolve_schema_file(xsd_dir: Path, schema_hint: str | None, root_element: str) -> Path:
    if schema_hint:
        candidate = xsd_dir / schema_hint
        if candidate.exists():
            return candidate

    fallback = {
        "mdfeProc": "procMDFe_v3.00.xsd",
        "procEventoMDFe": "procEventoMDFe_v3.00.xsd",
    }
    file_name = fallback.get(root_element)
    if file_name is None:
        raise ValueError(f"Sem mapeamento de schema para root '{root_element}'")

    candidate = xsd_dir / file_name
    if not candidate.exists():
        raise FileNotFoundError(f"XSD não encontrado: {candidate}")
    return candidate


def run_pipeline(config: PipelineConfig) -> list[ProcessResult]:
    xsd_dir = config.xsd_dir.resolve()
    xml_dir = config.xml_dir.resolve()
    schemas_dir = config.schemas_dir.resolve()
    output_dir = config.output_dir.resolve()

    ensure_dir(schemas_dir)
    ensure_dir(output_dir)

    flattened_dir = schemas_dir / "flattened"
    ensure_dir(flattened_dir)

    xsd_cache: dict[Path, XMLSchema] = {}
    avro_cache: dict[str, dict] = {}

    xml_files = sorted(xml_dir.glob("*.xml"))
    if not xml_files:
        raise ValueError(f"Nenhum XML encontrado em {config.xml_dir}")

    results: list[ProcessResult] = []

    for xml_file in xml_files:
        payload_element, schema_hint = extract_payload_from_proc(xml_file)
        _normalize_payload_datetime_values(payload_element)
        root_element = local_name(payload_element.tag)
        payload_bytes = b'<?xml version="1.0" encoding="UTF-8"?>\n' + etree.tostring(
            payload_element, encoding="UTF-8"
        )

        xsd_path = _resolve_schema_file(xsd_dir, schema_hint, root_element)

        flattened_xsd = flattened_dir / f"{xsd_path.stem}_flattened.xsd"
        if not flattened_xsd.exists():
            flatten_xsd(xsd_path, flattened_xsd)

        schema = xsd_cache.get(xsd_path)
        if schema is None:
            schema = XMLSchema(str(xsd_path.resolve()))
            xsd_cache[xsd_path] = schema

        schema.validate(payload_bytes)

        avro_key = f"{xsd_path.stem}:{root_element}"
        avro_schema = avro_cache.get(avro_key)
        avro_schema_file = schemas_dir / f"{root_element}.avsc"

        if avro_schema is None:
            avro_schema = generate_avro_schema(schema, root_element)
            avro_cache[avro_key] = avro_schema
            avro_schema_file.write_text(json.dumps(avro_schema, indent=2, ensure_ascii=False) + "\n")

        decoded = decode_xml_to_python(schema, payload_bytes)
        avro_record = convert_record_to_avro(avro_schema, decoded)
        parsed = parse_schema(avro_schema)

        output_file = output_dir / f"{xml_file.stem}.avro"
        with output_file.open("wb") as fp:
            writer(fp, parsed, [avro_record], codec=config.codec)

        results.append(
            ProcessResult(
                xml_file=xml_file,
                root_element=root_element,
                schema_used=xsd_path,
                avro_schema=avro_schema_file,
                avro_output=output_file,
            )
        )

    return results
