# Decisões Técnicas

## Ferramentas

- `xmlschema`: parse/validação XSD + decode XML com namespaces.
- `lxml`: parsing robusto de XML/XSD e manipulação do flatten.
- `fastavro`: validação implícita do record e serialização binária Avro.

## XSD Principal e Root

- XMLs de entrada usam envelope externo `proc`.
- Payload real é o primeiro filho de `proc`:
  - `procEventoMDFe` → `procEventoMDFe_v3.00.xsd`
  - `mdfeProc` → `procMDFe_v3.00.xsd`

## Namespaces

- Namespace MDF-e: `http://www.portalfiscal.inf.br/mdfe`
- Namespace assinatura digital: `http://www.w3.org/2000/09/xmldsig#`

## Mapeamento XSD → Avro

- `xs:string` → `string`
- `xs:int` e variações inteiras → `int`/`long`
- `xs:decimal` → `bytes` + `logicalType=decimal`
- `xs:date` → `int` + `logicalType=date`
- `xs:dateTime` (e derivados) → `long` + `logicalType=timestamp-millis`
- `xs:boolean` → `boolean`
- `xs:complexType` → `record`
- `xs:sequence` → ordem de fields no record
- `xs:choice` → fields opcionais (estratégia prática)
- `xs:attribute` → field `attr_<nome>`
- `minOccurs=0` → union com `null`
- `maxOccurs>1` → `array`
- `restriction/enumeration` → `enum`
- `extension` → herança colapsada no record final (campos herdados presentes no tipo resolvido)

## Estrutura intermediária

XML validado → decode `dict` → normalização de chaves/atributos → coerção de tipos Avro.
