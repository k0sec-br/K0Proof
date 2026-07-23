# Arquitetura

**Status:** arquitetura incremental; Scenario Manifest `0.1` experimental

## Objetivos arquiteturais

- integrar o ciclo completo sem criar uma plataforma pesada;
- separar conteúdo revisável de recursos efêmeros;
- reproduzir entradas relevantes por seed;
- manter componentes substituíveis e padrões abertos;
- impedir que detecção consulte ground truth;
- falhar de forma segura e limpar recursos;
- funcionar localmente sem serviços externos obrigatórios.

## Visão de contexto

```text
Contribuidor ──cria/revisa──> Scenario Pack versionado
                                    │
Participante/CI ──solicita──> K0Proof Runner
                                    │
                                    ├──> Container engine local
                                    ├──> Telemetria local
                                    └──> Relatório/exportações
```

O host, a engine de containers e o Git são limites externos. O Runner não deve receber segredos de organização nem acessar serviços externos durante um cenário.

## Arquitetura híbrida

### Estático e versionado

- manifest e critérios;
- aplicação vulnerável e corrigida;
- definição do laboratório;
- emulação segura;
- regras de detecção;
- mapeamentos e ground truth;
- controles benignos;
- material didático e testes.

Esses elementos são intencionais, revisáveis e alterados por pull request. Vulnerabilidades não são geradas por IA durante a execução.

### Dinâmico e efêmero

- containers, redes e volumes;
- usuários, credenciais e dados fictícios;
- portas locais e identificadores da sessão;
- horários, intervalos e ruído;
- resultados intermediários.

Por padrão, o Runner remove tudo ao terminar. Somente relatório e logs explicitamente exportados permanecem.

## Componentes previstos

### Scenario repository

Descobre packs locais sem buscar código remoto durante a execução. Resolve caminhos dentro da raiz do pack e rejeita traversal.

### Manifest validator

Implementado como pacote Python sem efeitos de runtime. O loader aceita um
único documento YAML UTF-8, limitado a 256 KiB, e rejeita aliases, chaves
duplicadas, campos desconhecidos e arquivos referenciados que escapem da raiz do
pack. Modelos Pydantic imutáveis validam a versão `0.1`, limites, política de
segurança e integridade das referências.

O JSON Schema é gerado a partir do modelo, e erros estruturados expõem campo,
mensagem e código sem serializar o payload bruto de entrada no contexto de
diagnóstico. O formato permanece experimental e está documentado em
[SCENARIO_FORMAT.md](SCENARIO_FORMAT.md) e no
[ADR 0004](adr/0004-experimental-scenario-manifest.md).

O validator não interpreta arquivos referenciados nem prova que Compose aplica
o contrato. Essa verificação cruzada pertence ao preflight do Lifecycle
orchestrator e precisa ocorrer antes da criação de recursos.

### Seed resolver

Aceita uma seed informada ou cria uma e a registra. Todas as fontes pseudoaleatórias controláveis devem derivar dela. Não se promete determinismo de timestamps ou scheduling da engine sem testes específicos.

### Lifecycle orchestrator

Coordena preflight, criação, health checks, atividade benigna, emulação, coleta, patch, reteste, relatório e cleanup. Cada etapa terá timeout e estado explícito.

### Runtime adapter

Primeiro adaptador planejado: Docker Compose. Uma interface pequena deve evitar acoplamento desnecessário e permitir avaliação futura de Podman rootless. Compatibilidade só será declarada após testes.

### Telemetry pipeline

Preserva registros brutos imutáveis e produz eventos normalizados derivados. O mapeamento deverá manter ligação entre os dois. JSON estruturado é o início proposto; Parquet e DuckDB dependem de avaliação.

### Detection adapter

Executará um subconjunto documentado de Sigma sobre eventos locais. Sigma é formato de regra, não motor; compatibilidade completa está fora do MVP. Ground truth não fará parte da entrada.

### Report builder

Compara expectativas e observações, registra seed, versões, evidências, detecções, falsos positivos, resultado corrigido, comportamento legítimo, consumo de recursos e limitações.

## Fluxo de execução proposto

```text
validate
  ↓
preflight ──falha──> sem recursos
  ↓
create isolated runtime
  ↓
seed + health checks
  ↓
benign activity + collection
  ↓
safe emulation on vulnerable version
  ↓
evidence + detection evaluation
  ↓
replace with patched version
  ↓
same seed + same emulation + legitimate tests
  ↓
report
  ↓
cleanup (sempre)
```

Falhas após a criação do runtime devem ir para cleanup por uma transição garantida. O relatório deve distinguir “ataque bloqueado” de “teste não executado”.

## Estado e artefatos

Diretório de execução proposto:

```text
.k0proof/runs/<run-id>/
├── metadata.json
├── raw/
├── normalized/
├── ground-truth/
└── report/
```

Esse layout é apenas conceitual e não deve ser implementado sem issue. `ground-truth/` exige controle de apresentação: não será incluído automaticamente em pacotes de investigação.

## Segurança

Controles obrigatórios para cenários:

- redes `internal: true` e nenhum serviço ligado também a rede com egress;
- portas, quando necessárias, ligadas a `127.0.0.1`;
- usuário não root;
- `privileged: false`;
- `cap_drop: [ALL]`, com exceções justificadas;
- `read_only: true` quando possível e volumes temporários explícitos;
- `no-new-privileges`;
- limites de CPU, memória, processos e tempo;
- imagens e dependências fixadas por versão; digest será avaliado para artefatos publicados;
- nenhum Docker socket ou diretório pessoal;
- cleanup idempotente;
- nenhuma credencial do host ou da organização.

Docker Compose documenta redes internas e opções como `read_only`, `cap_drop` e limites de CPU; seu suporte será verificado na implementação. [Rootless mode](https://docs.docker.com/engine/security/rootless/) e Podman rootless reduzem privilégios do daemon/runtime, mas não substituem o threat model.

Containers não são considerados isolamento suficiente para malware, exploração de kernel ou conteúdo não confiável arbitrário. Consulte [THREAT_MODEL.md](THREAT_MODEL.md).

## Dados e normalização

Cada evento normalizado deve apontar à origem bruta, versão do mapeamento e timestamp de ingestão. OCSF será referência para vocabulário e estrutura, não uma alegação automática de conformidade.

Exemplo conceitual:

```text
remote_addr / client_address / sourceIp → source.ip
```

Conversões não devem descartar o valor original. Dados de laboratório são fictícios; logs não recebem um atalho como `malicious: true`.

## Detecção

O primeiro subconjunto poderá considerar seleções, AND, OR, NOT, contagem, agrupamento e janelas de tempo. A lista final depende de casos de uso e testes. Regras deverão declarar log source, campos necessários, hipóteses e falsos positivos esperados.

[Sigma](https://github.com/SigmaHQ/sigma-specification) define o formato; um adaptador local será responsabilidade do K0Proof. Não será permitido chamar um SIEM externo por padrão.

## Stack avaliada

- Python 3.11 ou superior: baseline implementada para pacote, validação e testes;
- Typer: CLI tipada e didática;
- Pydantic: adotado para o contrato tipado e JSON Schema experimental;
- PyYAML: adotado com loader seguro e restrições adicionais;
- pytest, Ruff e mypy: adotados para testes, lint, formatação e tipagem;
- Docker Compose: descrição local de serviços, redes e volumes;
- JSON: representação inicial legível;
- Parquet/DuckDB: candidatos para análise eficiente;
- pySigma: candidato para parsing/conversão.

Typer, Docker Compose como implementação de runtime, Parquet, DuckDB e pySigma
continuam planejados ou em avaliação. Cada dependência deve justificar
benefício, custo, complexidade, impacto em contribuidores e recursos.

## Qualidade

Testes do manifest já cobrem schema, parsing defensivo, limites, referências,
paths, exemplos e entradas inseguras. Testes futuros cobrirão CLI, seed, ciclo de
vida, cleanup, isolamento, integração, cenário, detecção, falso positivo, patch,
comportamento legítimo e documentação. CI de pull requests não receberá segredos
e não executará cenários não confiáveis com privilégios.

## Referências

- [Docker Compose](https://docs.docker.com/compose/)
- [Docker Compose networking](https://docs.docker.com/compose/how-tos/networking/)
- [Docker Compose services](https://docs.docker.com/reference/compose-file/services/)
- [OCSF Schema](https://github.com/ocsf/ocsf-schema)
- [Sigma Rules Specification](https://github.com/SigmaHQ/sigma-specification/blob/main/specification/sigma-rules-specification.md)
- [MITRE ATT&CK](https://attack.mitre.org/)
- [MITRE D3FEND](https://d3fend.mitre.org/)
- [Attack Flow](https://ctid.mitre.org/projects/attack-flow/)
