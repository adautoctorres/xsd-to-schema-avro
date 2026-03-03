from pathlib import Path

from app.utils import avro_namespace_from_uri, sanitize_name
from app.xsd_analysis import discover_schema_chain


def test_sanitize_name():
    assert sanitize_name("123-campo") == "n_123_campo"
    assert sanitize_name("xNome") == "xNome"


def test_namespace_from_uri():
    assert avro_namespace_from_uri("http://www.portalfiscal.inf.br/mdfe") == "br.inf.portalfiscal.www"


def test_discover_schema_chain_contains_root():
    root = Path("XSDs/procMDFe_v3.00.xsd")
    chain = discover_schema_chain(root)
    assert root.resolve() in chain
