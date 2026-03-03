# xsd-to-schema-avro

Converte documentos XML fiscais brasileiros (MDF-e v3.00) em arquivos binários Avro, derivando o schema Avro diretamente dos XSDs oficiais com resolução automática de `xs:include` e `xs:import`.

## Pré-requisitos

- Python 3.11+

## Instalação

```bash
make install
```

Cria `.venv` e instala as dependências fixadas em `requirements.txt`.

## Uso

Coloque os XMLs de entrada na pasta `DFes/` e execute:

```bash
make run              # codec deflate (padrão)
make run-snappy       # codec snappy
make run-null         # sem compressão
```

Ou diretamente com argumentos customizados:

```bash
.venv/bin/python -m app.cli \
  --xsd-dir XSDs \
  --xml-dir DFes \
  --schemas-dir schemas \
  --output-dir output \
  --codec deflate
```

### Saída gerada

| Caminho | Descrição |
|---|---|
| `schemas/<root>.avsc` | Schema Avro gerado por tipo de documento |
| `schemas/flattened/*_flattened.xsd` | XSD com includes/imports inlineados |
| `output/<nome>.avro` | Arquivo binário Avro por XML processado |

Para inspecionar um arquivo Avro gerado:

```bash
make preview AVRO_FILE=output/proc1.avro
```

## Tipos de documento suportados

| Root element XML | XSD principal |
|---|---|
| `mdfeProc` | `procMDFe_v3.00.xsd` |
| `procEventoMDFe` | `procEventoMDFe_v3.00.xsd` |

O root element é detectado automaticamente pelo primeiro filho do elemento `<proc>` do XML de entrada.

## Testes

```bash
make test
```

## Pipeline

```
DFes/*.xml
  │
  ▼
Extração do payload (unwrap <proc>)
  │
  ▼
Resolução do XSD principal (XSDs/)
  │
  ├─> Flatten de includes/imports → schemas/flattened/
  │
  ▼
Validação XML contra XSD (xmlschema)
  │
  ▼
Geração do Avro Schema (.avsc) → schemas/
  │
  ▼
Decode XML → dict Python (xmlschema.to_dict)
  │
  ▼
Coerção de tipos para Avro (decimal, date, timestamp, enum, array)
  │
  ▼
Serialização binária (fastavro) → output/*.avro
```

## Mapeamento XSD → Avro

| XSD | Avro |
|---|---|
| `xs:string` | `string` |
| `xs:int`, `xs:integer`, variações | `int` / `long` |
| `xs:decimal` | `bytes` + `logicalType: decimal` |
| `xs:date` | `int` + `logicalType: date` |
| `xs:dateTime` e derivados | `long` + `logicalType: timestamp-millis` |
| `xs:boolean` | `boolean` |
| `xs:complexType` | `record` |
| `restriction/enumeration` | `enum` |
| `minOccurs=0` | union `["null", T]` com `default: null` |
| `maxOccurs>1` | `{"type": "array", "items": T}` |
| `xs:attribute` | field `attr_<nome>` |

Compatibilidade de schema adota estratégia **BACKWARD**: novos campos devem ser opcionais com `default: null`.

## Dependências

| Pacote | Uso |
|---|---|
| `xmlschema` | Parse e validação de XSD; decode XML → dict |
| `lxml` | Manipulação de árvore XML/XSD para o flatten |
| `fastavro` | Serialização binária Avro |
| `pytest` | Testes |

## Limpeza

```bash
make clean   # remove schemas/, output/, .pytest_cache, __pycache__
```
