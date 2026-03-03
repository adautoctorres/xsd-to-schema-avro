# Arquitetura Proposta

## Componentes

- `app/xsd_analysis.py`: análise de XSD principal, includes/imports e elementos globais.
- `app/xsd_flattener.py`: construção de XSD flattenizado com árvore de includes resolvida.
- `app/avro_generator.py`: mapeamento XSD → Avro Schema.
- `app/xml_to_avro.py`: transformação XML decodificado → estrutura compatível com Avro.
- `app/pipeline.py`: orquestração do fluxo completo e escrita de `.avro`.
- `app/cli.py`: interface de execução.

## Fluxo Step-by-Step

1. Leitura dos XSDs raiz (`procMDFe_v3.00.xsd` e `procEventoMDFe_v3.00.xsd`) conforme `schema` no XML.
2. Resolução de include/import (grafo de dependência).
3. Geração de XSD flattenizado em `schemas/flattened`.
4. Geração de Avro Schema por root element em `schemas/`.
5. Validação do payload XML contra XSD oficial.
6. Transformação XML → objeto Python normalizado.
7. Conversão de tipos lógicos e cardinalidades para contrato Avro.
8. Serialização binária em container Avro (`.avro`) na pasta `output/`.

## Estrutura Avro (Container)

- Header com magic bytes `Obj\x01`.
- Metadata com schema writer (`avro.schema`) e codec (`deflate` por padrão).
- Blocos de registros binários.

## Compatibilidade

- Estratégia padrão: **BACKWARD**.
- Campos opcionais são modelados como union `['null', T]` com default `null`.
- Repetição (`maxOccurs > 1`) vira array.
