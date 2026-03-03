from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from xmlschema import XMLSchema

from .utils import avro_namespace_from_uri, sanitize_name, xsd_local_name


@dataclass
class AvroBuildContext:
    namespace: str
    counter: int = 0

    def unique_name(self, base: str) -> str:
        self.counter += 1
        safe = sanitize_name(base or "Record")
        return f"{safe}_{self.counter}"


def _element_name(element: Any, default: str = "field") -> str:
    name = getattr(element, "local_name", None)
    if name:
        return name
    name = xsd_local_name(getattr(element, "name", None))
    if name:
        return name
    return default


def _primitive_for_xsd_type(xsd_type: Any, ctx: AvroBuildContext) -> dict[str, Any] | str:
    name = xsd_local_name(getattr(xsd_type, "name", None)).lower()

    if hasattr(xsd_type, "enumeration") and getattr(xsd_type, "enumeration"):
        symbols = [sanitize_name(str(value)) for value in xsd_type.enumeration]
        enum_name = ctx.unique_name(getattr(xsd_type, "local_name", None) or name or "EnumType")
        return {
            "type": "enum",
            "name": enum_name,
            "namespace": ctx.namespace,
            "symbols": symbols[:500],
        }

    if "decimal" in name:
        total_digits = getattr(xsd_type, "total_digits", None) or 18
        fraction_digits = getattr(xsd_type, "fraction_digits", None) or 2
        return {
            "type": "bytes",
            "logicalType": "decimal",
            "precision": int(total_digits),
            "scale": int(fraction_digits),
        }
    if name in {"date"}:
        return {"type": "int", "logicalType": "date"}
    if name in {"datetime", "datetimetz", "datetimeutc", "tdatetimeutc"}:
        return {"type": "long", "logicalType": "timestamp-millis"}
    if name in {"boolean"}:
        return "boolean"
    if name in {"byte", "short", "int", "integer", "nonnegativeinteger", "positiveinteger"}:
        return "int"
    if name in {"long", "unsignedint", "unsignedlong"}:
        return "long"
    if name in {"float"}:
        return "float"
    if name in {"double"}:
        return "double"

    return "string"


def _wrap_occurrence(field_type: Any, min_occurs: int, max_occurs: int | None) -> Any:
    wrapped: Any = field_type

    if max_occurs is None or (isinstance(max_occurs, int) and max_occurs > 1):
        wrapped = {"type": "array", "items": wrapped}

    if min_occurs == 0:
        wrapped = ["null", wrapped]

    return wrapped


def _build_type_for_element(element: Any, ctx: AvroBuildContext) -> Any:
    xsd_type = element.type

    if getattr(xsd_type, "is_complex", lambda: False)():
        return _build_record_from_complex_type(xsd_type, _element_name(element, "Record"), ctx)

    return _primitive_for_xsd_type(xsd_type, ctx)


def _build_record_from_complex_type(xsd_type: Any, fallback_name: str, ctx: AvroBuildContext) -> Any:
    record_name = ctx.unique_name(getattr(xsd_type, "local_name", None) or fallback_name or "Record")

    fields: list[dict[str, Any]] = []

    content = getattr(xsd_type, "content", None)
    if content is not None and hasattr(content, "iter_elements"):
        for child in content.iter_elements():
            child_name = sanitize_name(_element_name(child))
            child_type = _build_type_for_element(child, ctx)
            field_type = _wrap_occurrence(child_type, child.min_occurs, child.max_occurs)
            field: dict[str, Any] = {"name": child_name, "type": field_type}
            if child.min_occurs == 0:
                field["default"] = None
            fields.append(field)

    for attr_name, attribute in getattr(xsd_type, "attributes", {}).items():
        name = sanitize_name(f"attr_{xsd_local_name(attr_name)}")
        attr_type = _primitive_for_xsd_type(attribute.type, ctx)
        if getattr(attribute, "use", "optional") != "required":
            field_type: Any = ["null", attr_type]
            default = None
        else:
            field_type = attr_type
            default = ""
        fields.append({"name": name, "type": field_type, "default": default})

    return {
        "type": "record",
        "name": record_name,
        "namespace": ctx.namespace,
        "fields": fields,
    }


def generate_avro_schema(schema: XMLSchema, root_element_name: str) -> dict[str, Any]:
    namespace = avro_namespace_from_uri(schema.target_namespace)
    ctx = AvroBuildContext(namespace=namespace)

    root_element = schema.elements.get(root_element_name)
    if root_element is None:
        for key, value in schema.elements.items():
            if key.endswith(root_element_name):
                root_element = value
                break

    if root_element is None:
        raise ValueError(f"Elemento raiz '{root_element_name}' não encontrado no XSD")

    top_type = _build_type_for_element(root_element, ctx)
    if not isinstance(top_type, dict) or top_type.get("type") != "record":
        raise ValueError("Tipo raiz não pôde ser convertido para record Avro")

    return top_type
