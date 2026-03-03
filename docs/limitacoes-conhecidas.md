# Limitações Conhecidas

- `xs:choice` é representado por campos opcionais no record, sem enforcement de exclusividade mútua.
- Facets complexas (`pattern`, `minInclusive`, etc.) não são totalmente traduzidas para validações Avro.
- Para imports multi-namespace, o flatten mantém referência absoluta do `schemaLocation` e resolve include localmente.
- Alguns XMLs fiscais podem conter valores textuais fora do padrão ISO estrito; o parser tenta normalizar, mas entradas inválidas continuam falhando.
