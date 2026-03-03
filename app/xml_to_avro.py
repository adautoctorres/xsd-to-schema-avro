from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Any

from xmlschema import XMLSchema

from .utils import normalize_iso_datetime, sanitize_name


def decode_xml_to_python(schema: XMLSchema, xml_data: bytes) -> dict[str, Any]:
    obj = schema.to_dict(
        xml_data,
        validation="lax",
        process_namespaces=False,
        strip_namespaces=True,
        attr_prefix="@",
    )
    if isinstance(obj, tuple) and obj:
        obj = obj[0]
    return _normalize_object(obj)


def _normalize_object(value: Any) -> Any:
    if isinstance(value, dict):
        normalized: dict[str, Any] = {}
        for key, val in value.items():
            if key.startswith("@"):
                out_key = sanitize_name(f"attr_{key[1:]}")
            elif key == "$":
                out_key = "value"
            else:
                out_key = sanitize_name(key)
            normalized[out_key] = _normalize_object(val)
        return normalized
    if isinstance(value, list):
        return [_normalize_object(item) for item in value]
    return value


def convert_record_to_avro(schema: Any, value: Any) -> Any:
    if isinstance(schema, list):
        non_null = [branch for branch in schema if branch != "null"]
        if value in (None, "", [], {}):
            return None
        if not non_null:
            return None
        return convert_record_to_avro(non_null[0], value)

    if isinstance(schema, str):
        if schema in {"string", "enum"}:
            return "" if value is None else str(value)
        if schema in {"int", "long"}:
            return 0 if value is None else int(value)
        if schema in {"double", "float"}:
            return 0.0 if value is None else float(value)
        if schema == "boolean":
            if value is None:
                return False
            if isinstance(value, bool):
                return value
            if value in {"1", 1, "true", "True", "S", "s"}:
                return True
            if value in {"0", 0, "false", "False", "N", "n"}:
                return False
            return bool(value)
        return value

    if not isinstance(schema, dict):
        return value

    schema_type = schema.get("type")
    logical_type = schema.get("logicalType")

    if schema_type == "array":
        if value is None:
            return []
        items = value if isinstance(value, list) else [value]
        return [convert_record_to_avro(schema["items"], item) for item in items]

    if schema_type == "record":
        value_dict = value if isinstance(value, dict) else {}
        out: dict[str, Any] = {}
        for field in schema.get("fields", []):
            name = field["name"]
            raw = value_dict.get(name)
            if raw is None and "default" in field:
                out[name] = field["default"]
            else:
                out[name] = convert_record_to_avro(field["type"], raw)
        return out

    if schema_type == "enum":
        if value is None:
            symbols = schema.get("symbols", [])
            return symbols[0] if symbols else "UNKNOWN"
        text = str(value)
        if text in schema.get("symbols", []):
            return text
        normalized = sanitize_name(text)
        if normalized in schema.get("symbols", []):
            return normalized
        symbols = schema.get("symbols", [])
        return symbols[0] if symbols else normalized

    if schema_type == "bytes" and logical_type == "decimal":
        if value is None or value == "":
            return None
        return Decimal(str(value))

    if schema_type == "int" and logical_type == "date":
        if value is None or value == "":
            return None
        if isinstance(value, int):
            return value
        parsed = date.fromisoformat(str(value))
        epoch = date(1970, 1, 1)
        return (parsed - epoch).days

    if schema_type == "long" and logical_type == "timestamp-millis":
        if value is None or value == "":
            return None
        if isinstance(value, int):
            return value
        clean = normalize_iso_datetime(str(value))
        parsed = datetime.fromisoformat(clean)
        return int(parsed.timestamp() * 1000)

    return convert_record_to_avro(schema_type, value)
