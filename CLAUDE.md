# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Commands

```bash
# Setup
make install          # create .venv and install dependencies

# Run pipeline
make run              # deflate codec (default)
make run-snappy       # snappy codec
make run-null         # no compression

# Run with custom args
.venv/bin/python -m app.cli --xsd-dir XSDs --xml-dir DFes --codec deflate

# Tests
make test             # run all tests
.venv/bin/python -m pytest -q tests/test_utils.py  # run single test file

# Preview an Avro file
make preview AVRO_FILE=output/proc4.avro

# Cleanup
make clean            # removes schemas/, output/, .pytest_cache, __pycache__
```

## Architecture

This project converts Brazilian fiscal XML documents (MDF-e) into binary Avro files, following the pipeline:

```
XSDs/ (raw XSD files)
  └─> xsd_analysis.py     discovers include/import dependency chain
  └─> xsd_flattener.py    inlines all includes into a single flattened XSD
  └─> avro_generator.py   walks xmlschema tree → produces .avsc (Avro schema JSON)

DFes/ (input XML files)
  └─> utils.py            extracts payload from wrapper <proc> element
  └─> xml_to_avro.py      xmlschema.to_dict() → normalized dict → coerced Avro types

pipeline.py             orchestrates all steps; driven by cli.py
schemas/                generated .avsc files + schemas/flattened/ flattened XSDs
output/                 binary .avro files
```

### Key design decisions

- **Envelope unwrapping**: Input XMLs have an outer `<proc>` wrapper. `extract_payload_from_proc()` extracts the real first child element as the payload.
- **XSD resolution**: `discover_schema_chain()` does a post-order DFS walk of `xs:include`/`xs:import` to build the ordered dependency list. `flatten_xsd()` then merges them into one file for reference.
- **Schema caching**: `pipeline.py` caches `XMLSchema` objects and generated Avro schemas by XSD path key to avoid redundant work across multiple XMLs.
- **Root element dispatch**: Root element name (`mdfeProc` or `procEventoMDFe`) maps to the corresponding XSD file. A `schema` attribute on the `<proc>` element can override this lookup.
- **Avro field naming**: All field names go through `sanitize_name()` — non-alphanumeric chars become `_`, digit-leading names get `n_` prefix. XSD attributes become `attr_<name>`.
- **Optional fields**: `minOccurs=0` → union `["null", T]` with `default: null`. `maxOccurs > 1` → `{"type": "array", "items": T}`.
- **Type mappings**: `xs:decimal` → `bytes/decimal` logical type; `xs:date` → `int/date`; `xs:dateTime` and variants → `long/timestamp-millis`; enumerations → Avro `enum`.
- **Namespace**: The Avro namespace is derived by reversing the XSD `targetNamespace` URI domain (e.g., `http://www.portalfiscal.inf.br/mdfe` → `br.inf.portalfiscal.www`).
- **Datetime normalization**: Several fiscal datetime fields (`dhConexao`, `dhEvento`, etc.) can have embedded whitespace; `_normalize_payload_datetime_values()` strips it before validation.

### Known limitations (from `docs/limitacoes-conhecidas.md`)

- `xs:choice` is rendered as optional fields with no mutual-exclusion enforcement.
- XSD facets like `pattern`, `minInclusive` are not translated to Avro constraints.
- Non-standard ISO datetime values may still fail parsing after normalization.
