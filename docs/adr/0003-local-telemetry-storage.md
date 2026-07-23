# ADR 0003: Local telemetry storage

- **Status:** accepted for exploration
- **Date:** 2026-07-23

## Contexto

O projeto precisa preservar logs brutos, normalizar eventos, montar timelines e avaliar detecções sem exigir Splunk, Elastic, OpenSearch ou serviço externo. O cenário básico deve caber em hardware de 8 GB.

## Decisão

Telemetria do MVP será local. JSON estruturado é o formato inicial de intercâmbio e debug. Parquet e DuckDB serão avaliados com protótipo e medições antes de virarem dependências obrigatórias.

OCSF será referência para nomes e conceitos de normalização, sem alegar conformidade integral antes de mapeamentos e testes.

## Consequências

### Positivas

- instalação leve e offline;
- artefatos reproduzíveis e exportáveis;
- investigação possível sem produto específico;
- JSON acessível a iniciantes.

### Negativas

- JSON pode consumir mais espaço e ser lento em consultas maiores;
- correlação temporal precisa de implementação local;
- Parquet/DuckDB adicionam dependências e conceitos;
- integração com SIEM fica para adaptadores futuros.

## Alternativas

- **SIEM obrigatório:** recursos ricos, mas custo e barreira de entrada altos.
- **SQLite apenas:** simples, porém menos adequado a alguns fluxos analíticos e interoperabilidade planejada.
- **Parquet/DuckDB desde o primeiro commit:** eficientes, mas prematuros sem volume e consultas reais.

## Referências

- [OCSF Schema](https://github.com/ocsf/ocsf-schema)
- [DuckDB documentation](https://duckdb.org/docs/)
- [Apache Parquet](https://parquet.apache.org/)
