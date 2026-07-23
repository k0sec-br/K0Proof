# ADR 0004: Experimental Scenario Manifest 0.1

- **Status:** accepted as an experimental contract
- **Date:** 2026-07-23

## Contexto

O Runner precisa validar um Scenario Pack sem criar recursos e sem interpretar
campos arbitrários como comandos. O rascunho anterior deixava decisões abertas
sobre a relação com Compose, versionamento, limites, ground truth, emulação,
telemetria e compatibilidade entre engines. Implementar o ciclo de vida antes
dessas fronteiras aumentaria o risco de command injection, path traversal,
configurações inseguras e migrações prematuras.

O contrato precisa descrever a Operação Eclipse, mas ainda não há experiência
operacional suficiente para declarar uma versão estável.

## Decisão

O K0Proof adota o Scenario Manifest `0.1` como contrato experimental, fechado e
validado por modelos Pydantic. A versão pode mudar de forma incompatível enquanto
permanecer experimental; qualquer mudança deve atualizar modelo, JSON Schema,
exemplos, testes e documentação no mesmo pull request.

As decisões do contrato são:

1. O manifest referencia uma definição Compose relativa ao pack e também declara
   serviços, redes, volumes, versões, limites e política de segurança permitidos.
   O Runner deverá comparar as duas representações antes de iniciar recursos.
2. O manifest não contém comandos shell, URLs de destino, variáveis de ambiente
   livres nem hooks. Emulação e controles benignos referenciam definições
   estruturadas e alvos por ID; os formatos dessas definições serão decididos nas
   issues que implementarem sua execução.
3. Tetos globais de tempo e recursos são inegociáveis. Um cenário pode escolher
   valores menores, nunca maiores ou ausentes.
4. `schema_version`, `scenario_version` e `seed.generator_version` são dimensões
   independentes.
5. O manifest declara apenas fontes de telemetria. Modelo de evento e
   normalização pertencem à fase de telemetria.
6. Detecções referenciam regras Sigma e IDs de fontes. Semântica de correlação e
   subconjunto suportado pertencem ao adaptador de detecção.
7. `compose` é a única engine aceita em `0.1`. Isso não declara compatibilidade
   completa com versões de Docker Compose ou Podman.
8. Ground truth fica em arquivo separado, é marcado como não visível ao
   participante e não pode ser referenciado por detecções.
9. O loader aceita um documento YAML UTF-8 limitado, rejeita aliases, chaves
   duplicadas, campos desconhecidos e paths não portáveis. Arquivos referenciados
   precisam permanecer dentro da raiz real do pack, inclusive após resolver
   symlinks.
10. IDs são únicos por coleção e todas as referências entre serviços, redes,
    volumes, emulação, telemetria, detecções, controles e assertions precisam
    existir.

Os limites e campos completos estão em
[SCENARIO_FORMAT.md](../SCENARIO_FORMAT.md). O arquivo
[`schema/manifest-v0.1.json`](../../schema/manifest-v0.1.json) é gerado a partir
do modelo Pydantic; não é uma segunda fonte de verdade.

## Consequências

### Positivas

- validação determinística e sem efeitos de runtime;
- erros estruturados por campo para futura CLI e integrações;
- superfície pequena, revisável e fechada;
- bloqueio antecipado de configurações proibidas pelo threat model;
- separação explícita entre contrato, conteúdo do pack e execução;
- schema JSON utilizável por editores e ferramentas.

### Negativas

- autores precisam declarar campos de segurança mesmo quando os únicos valores
  aceitos são seguros;
- manifest e Compose duplicam parte da intenção e exigirão verificação cruzada;
- o contrato experimental pode exigir migrações;
- o validator não prova sozinho que uma definição Compose ou um arquivo
  referenciado implementa o comportamento declarado;
- Pydantic e PyYAML passam a ser dependências de runtime.

## Alternativas

- **Usar apenas Compose:** não representa seed, versões, detecção, ground truth,
  controles benignos ou critérios de regressão.
- **Manifest permissivo com extensões livres:** reduz mudanças de schema, mas
  amplia a superfície de execução e torna a revisão de segurança ambígua.
- **Comandos shell no manifest:** é flexível, porém incompatível com o limite de
  confiança e com a allowlist de alvos do MVP.
- **Estabilizar `1.0` agora:** daria uma promessa de compatibilidade sem
  implementações e migrações suficientes para sustentá-la.

## Validação posterior

Antes de criar containers, a fase de ciclo de vida deverá:

- comparar serviços, redes, volumes, build targets, health checks, portas e
  controles da definição Compose com o manifest;
- rejeitar imagens ou dependências não fixadas conforme a política que for
  aprovada;
- comprovar egress negado e publicação somente em loopback;
- aplicar e medir limites de runtime;
- garantir cleanup idempotente.
