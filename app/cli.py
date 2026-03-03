from __future__ import annotations

import argparse
from pathlib import Path

from .pipeline import PipelineConfig, run_pipeline


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Converte XML MDF-e para Avro a partir de XSD com include/import resolvidos"
    )
    parser.add_argument("--xsd-dir", type=Path, default=Path("XSDs"))
    parser.add_argument("--xml-dir", type=Path, default=Path("DFes"))
    parser.add_argument("--schemas-dir", type=Path, default=Path("schemas"))
    parser.add_argument("--output-dir", type=Path, default=Path("output"))
    parser.add_argument("--codec", choices=["null", "deflate", "snappy"], default="deflate")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cfg = PipelineConfig(
        xsd_dir=args.xsd_dir,
        xml_dir=args.xml_dir,
        schemas_dir=args.schemas_dir,
        output_dir=args.output_dir,
        codec=args.codec,
    )

    results = run_pipeline(cfg)
    print(f"Processados {len(results)} XML(s).")
    for item in results:
        print(
            f"- {item.xml_file.name} -> {item.avro_output} "
            f"(root={item.root_element}, xsd={item.schema_used.name})"
        )


if __name__ == "__main__":
    main()
