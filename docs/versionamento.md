# Estratégia de Versionamento e Evolução

## Princípios

- Compatibilidade padrão: BACKWARD.
- Cada versão oficial MDF-e gera novo schema Avro versionado por pasta/tag.
- Contratos externos (SEFAZ) separados de contratos internos (consumo analítico).

## Estratégia

1. Publicar schema writer com versionamento semântico.
2. Adicionar novos campos como opcionais com default `null`.
3. Evitar remoção/renomeação de campos existentes.
4. Manter validação XSD antes da transformação.
5. Automatizar diff de schemas para detectar quebra de compatibilidade.

## Trade-offs

- Mapeamento estrito preserva semântica fiscal, mas aumenta complexidade.
- Mapeamento muito permissivo simplifica ingestão, mas pode perder fidelidade.
