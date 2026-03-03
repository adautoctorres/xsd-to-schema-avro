# Prompt — Geração de Schema Avro e Arquivos Binários Avro a partir de XSD 

Você é um especialista em Engenharia de Dados, XML Schema (XSD), contratos de dados, serialização de dados e Apache Avro.

---

## 🎯 Objetivo

Dada uma pasta contendo múltiplos arquivos `.xsd`, alguns dos quais utilizam `xs:include` e/ou `xs:import`, gere uma solução seguindo as **melhores práticas arquiteturais** para:

- Interpretar corretamente toda a hierarquia de schemas  
- Resolver includes/imports  
- Identificar o elemento raiz correto  
- Gerar um **schema Avro válido, consistente e evolutivo**  
- Utilizar os schemas gerados para **serializar documentos XML em arquivos binários no formato Avro (.avro)**  
- Garantir compatibilidade evolutiva (backward/forward)

---

## 📂 Contexto obrigatório

Antes de propor qualquer solução:

1. Analise a pasta **XSDs**.
2. Identifique:
   - Qual é o XSD principal.
   - Como os includes/imports estão organizados.
   - Qual é o elemento root do documento XML.
   - Namespaces utilizados.
   - ComplexTypes reutilizados.
   - Elementos opcionais vs obrigatórios.
   - Elementos com `maxOccurs > 1`.
   - Uso de `choice`, `sequence`, `restriction`, `extension`.

3. Identifique qual XML utiliza esse XSD:
   - Entenda a estrutura real do documento.
   - Valide qual é o root element real do XML.
   - Confirme cardinalidades na prática.

---

## 📌 Requisitos da solução

A resposta deve propor:

---

### 1️⃣ Estratégia Técnica

- Como consolidar os XSDs (resolver includes/imports).
- Deve gerar um XSD flattenizado com árvore resolvida.
- Ferramentas recomendadas para:
  - Parse do XSD
  - Geração do Avro Schema
  - Serialização binária Avro
- Como tratar namespaces.
- Estratégia para mapear XML real → objeto intermediário → Avro.

---

### 2️⃣ Mapeamento XSD → Avro

Explique como converter:

- `xs:string`
- `xs:decimal`
- `xs:int`
- `xs:date`
- `xs:dateTime`
- `xs:boolean`
- `xs:complexType`
- `xs:sequence`
- `xs:choice`
- `xs:attribute`
- `minOccurs=0`
- `maxOccurs>1`
- `restriction`
- `enumeration`

Explique como representar:

- Campos opcionais (union com null).
- Listas (array).
- Enum (Avro enum).
- Tipos reutilizáveis (named types).
- Extensões (inheritance).
- Precisão e escala de `decimal` usando logicalType.

---

### 3️⃣ Geração de Arquivo Binário Avro

A solução deve detalhar:

- Como carregar o schema Avro gerado.
- Como transformar o XML em estrutura compatível com o schema.
- Como validar o dado contra o schema.
- Como serializar no formato binário Avro (`.avro`).
- Como lidar com campos ausentes opcionais.
- Como lidar com listas vazias vs null.
- Como tratar tipos lógicos (date, timestamp, decimal).

Explique:

- Estrutura do container file Avro.
- Uso de compressão (snappy, deflate).
- Quando gerar arquivo Avro vs mensagem Avro para Kafka.

---

### 4️⃣ Boas Práticas Arquiteturais

A solução deve considerar:

- Compatibilidade de schema (BACKWARD como padrão).
- Versionamento.
- Namespace consistente.
- Separação entre contratos internos e externos.
- Estratégia para evolução do XSD oficial (ex: novas versões do MDF-e).
- Validação prévia do XML contra XSD antes da conversão.
- Estratégia para automação do processo.

---

### 5️⃣ Arquitetura Proposta

A resposta deve conter:

- Arquitetura recomendada (componentes e responsabilidades).
- Fluxo de processamento step-by-step:
  1. Leitura XSD
  2. Resolução de includes/imports
  3. Geração Avro Schema
  4. Validação XML
  5. Transformação XML → objeto
  6. Serialização para `.avro`
- Estratégia automatizável.
- Exemplo de Avro gerado para o elemento root.
- Exemplo conceitual de conversão de um XML para registro Avro.
- Riscos e pontos de atenção.
- Alternativas e trade-offs.

---

## ⚠️ Restrições

- Não gerar solução superficial.
- Não ignorar includes/imports.
- Não gerar Avro simplificado que perca semântica do XSD.
- Não remover campos obrigatórios.
- Preservar fidelidade estrutural ao XML original.
- Não ignorar tratamento correto de tipos lógicos e decimais.
- Sempre gerar os binários a partir dos schemas Avro criados
- Não assumir comportamento não definido no XSD sem justificar

---

## 🎯 Nível esperado

Resposta no nível de:

- Engenheiro de Dados Sênior.
- Especialista em contratos de dados.
- Experiência com documentos fiscais eletrônicos brasileiros (ex: MDF-e).
- Experiência prática com serialização binária Avro e pipelines de dados.

# 🏗 Arquitetura Proposta

A resposta deve conter:

## Fluxo Step-by-Step

1. Leitura XSD principal
2. Resolução de includes/imports
3. Construção da árvore consolidada
4. Geração dos Schemas Avro
5. Salvamento na pasta `schemas`
6. Validação XML contra XSD
7. Transformação XML → estrutura Python
8. Serialização para `.avro`
9. Salvamento na pasta `output`
10. Leitura dos XMLs

---

# 📁 Estrutura do Projeto (Obrigatória)

O projeto deve criar:

- schemas/ → Schemas Avro gerados
- output/ → Arquivos binários .avro produzidos
- app/ → Código Python
- docs/ → Documentação do projeto

---

# ⚙️ Configuração do Projeto

A solução deve incluir:

## Makefile

Com comandos para:

- Criar ambiente virtual Python
- Instalar dependências
- Executar o projeto
- Rodar testes
- Limpar artefatos

## requirements.txt

- Todas as dependências necessárias
- Versões fixadas

## Documentação

Criar pasta `docs` contendo:

- Arquitetura
- Decisões técnicas
- Estratégia de versionamento
- Como executar
- Como testar
- Limitações conhecidas

---

