# Proposta de formato de cenário

**Status:** rascunho para discussão; não é um schema final
**Decisão necessária:** issue e ADR antes de estabilizar campos ou versões

## Princípios

- legível e revisável em YAML;
- validável antes de criar recursos;
- comportamento ofensivo restrito a alvos declarados;
- caminhos confinados à raiz do Scenario Pack;
- limites explícitos, sem defaults inseguros;
- versões vulnerável e corrigida identificáveis;
- ground truth separado de telemetria e detecção;
- compatibilidade versionada;
- extensões futuras sem prometer suporte atual.

## Estrutura do pack

```text
scenarios/<scenario-id>/
├── manifest.yml
├── lab/
├── emulation/
├── detections/
├── telemetry/
├── remediation/
├── benign-controls/
├── lesson/
└── tests/
```

Diretórios podem começar vazios em um exemplo de schema, mas um cenário publicável precisará satisfazer todos os critérios do nível de maturidade definido futuramente.

## Seções candidatas do manifest

| Seção | Responsabilidade |
| --- | --- |
| `schema_version` | versão do contrato do manifest |
| `id`, `name`, `description` | identidade e explicação |
| `authors` | autoria preservada |
| `difficulty`, `prerequisites` | experiência educacional |
| `runtime` | engine, versão e timeouts |
| `services` | serviços e builds/imagens permitidos |
| `networks`, `volumes` | topologia e armazenamento efêmero |
| `seed` | estratégia e dados controlados |
| `versions` | referências vulnerável e corrigida |
| `emulation` | ações estruturadas e alvos internos |
| `telemetry` | fontes, raw data e normalização |
| `detections` | regras e subconjunto necessário |
| `ground_truth` | resposta separada |
| `benign_controls` | ações e resultados legítimos |
| `assertions` | critérios de aprovação |
| `resources` | CPU, memória, PIDs, disco e duração |
| `security` | requisitos verificáveis |
| `mappings` | ATT&CK, D3FEND, OWASP e referências |

## Exemplo ilustrativo

O trecho abaixo serve para discussão e deve falhar em uma futura validação se campos obrigatórios ainda não estiverem definidos:

```yaml
schema_version: "0-draft"
id: operation-eclipse
name: Operation Eclipse
description: Reproducible authentication and access-control incident regression lab.
authors:
  - name: K0Proof contributors
difficulty: beginner

runtime:
  engine: compose
  total_timeout_seconds: 600
  egress: denied

versions:
  vulnerable:
    service: application
    build_target: vulnerable
  patched:
    service: application
    build_target: patched

seed:
  required: true
  generator_version: "draft"

resources:
  max_memory_megabytes: 4096
  max_cpus: 2
  max_processes: 256

security:
  privileged: false
  root_user: false
  docker_socket: false
  host_paths: []
  published_host: 127.0.0.1

mappings:
  attack: []
  d3fend: []
  owasp: []
```

Não há comandos shell, credenciais ou imagens reais no exemplo. A estrutura de `emulation`, `telemetry`, `detections`, `ground_truth`, `benign_controls` e `assertions` foi intencionalmente omitida até que casos de uso sejam discutidos.

## Validações propostas

### Identidade

- `id` em kebab-case, estável e único;
- versão de schema suportada;
- autores e licença do conteúdo;
- dificuldade dentro de enumeração documentada.

### Paths e execução

- caminhos relativos canonicalizados dentro do pack;
- sem `..`, symlink escapando da raiz ou glob irrestrito;
- ações em listas estruturadas, sem shell arbitrário;
- destino de emulação deve ser um serviço declarado;
- nenhum hostname/IP fornecido externamente.

### Runtime

- egress negado;
- portas somente em loopback;
- usuário não root, capabilities removidas e sem privilégio;
- nenhuma montagem do Docker socket, devices ou paths do host;
- timeouts e limites maiores que zero e abaixo de tetos globais;
- volumes efêmeros, salvo exportação explícita.

### Integridade do exercício

- versões vulnerável e corrigida distintas e rastreáveis;
- mesma seed aceita por ambas;
- evidências esperadas possuem origem definida;
- ground truth não aparece como input de detecção;
- pelo menos um controle benigno e um teste legítimo;
- critérios distinguem resultado funcional, detecção e cleanup.

## Versionamento

`schema_version` deve versionar breaking changes do formato. A versão do cenário é uma dimensão separada. A política exata só será definida quando houver protótipo e testes de migração.

## Extensibilidade

Campos desconhecidos devem ser rejeitados nas seções de segurança e execução. Metadados educacionais podem aceitar extensões namespaced futuramente. Não haverá hooks arbitrários como mecanismo de extensão no MVP.

## Perguntas para a issue de schema

1. Manifest referencia Compose ou descreve serviços de forma independente?
2. Como representar ações sem criar uma linguagem de shell?
3. Quais limites são globais e quais podem ser reduzidos pelo cenário?
4. Como versionar geradores de seed?
5. Quais campos OCSF entram no mínimo normalizado?
6. Correlação Sigma pertence ao manifest ou às regras?
7. Como validar compatibilidade Compose/Podman?
8. Como empacotar ground truth sem expô-lo no modo investigação?

## Referências

- [Compose Specification](https://docs.docker.com/reference/compose-file/)
- [Sigma Rules Specification](https://github.com/SigmaHQ/sigma-specification/blob/main/specification/sigma-rules-specification.md)
- [OCSF Schema](https://github.com/ocsf/ocsf-schema)
- [MITRE ATT&CK](https://attack.mitre.org/)
- [MITRE D3FEND](https://d3fend.mitre.org/)
