# K0Proof

> Testes de regressão para o ciclo completo de um incidente de segurança.

K0Proof é uma iniciativa open source da comunidade brasileira de cibersegurança [K0Sec](https://github.com/k0sec-br). O projeto pretende permitir a criação, execução, investigação e validação de laboratórios reproduzíveis que conectem ataque seguro, evidência, detecção, correção e reteste.

**English:** K0Proof is an early-stage open source project for reproducible cybersecurity incident regression labs. English documentation and contributor support will grow with the community.

## Estado atual

> [!WARNING]
> O K0Proof está em desenvolvimento inicial e ainda não está pronto para uso
> real. Não há Runner, CLI funcional ou cenário executável nesta versão.

A fundação do projeto está concluída. O contrato experimental `0.1` do Scenario
Manifest possui modelos Pydantic, loader YAML defensivo, JSON Schema, exemplos e
testes. Ele valida arquivos sem iniciar recursos; nenhuma compatibilidade
completa com Sigma, OCSF, Docker Compose ou Podman foi implementada ou prometida.

## O problema

Laboratórios de cibersegurança frequentemente exigem infraestrutura pesada ou cobrem apenas uma parte do exercício. O K0Proof busca integrar o ciclo completo sem substituir projetos especializados:

```text
ataque seguro → evidência → investigação → detecção → correção → reteste → prova
```

A combinação é o diferencial proposto: transformar um comportamento de incidente em um teste automatizado e reproduzível, incluindo controles benignos para verificar que o uso legítimo continua funcionando.

## Como deverá funcionar

Um **Scenario Pack** versionará a aplicação vulnerável e corrigida, a emulação segura, as regras, os controles benignos, o material didático e os critérios de aprovação. O futuro **K0Proof Runner** deverá criar um ambiente local efêmero, executar o cenário com uma seed reproduzível, preservar telemetria bruta e normalizada, aplicar a correção, repetir o teste e gerar um relatório.

Elementos estáticos serão revisados por pull request. Containers, rede, dados fictícios, horários e identificadores serão gerados durante a execução e removidos ao final. Ground truth ficará separado dos logs entregues ao participante.

Leia a [especificação do produto](docs/PRODUCT_SPEC.md), a [arquitetura](docs/ARCHITECTURE.md) e a [proposta de formato de cenário](docs/SCENARIO_FORMAT.md).

## Arquitetura resumida

```text
Scenario Pack versionado
        │
        ▼
validação → ambiente efêmero → emulação/atividade benigna
        │                          │
        └──────── telemetria ──────┘
                       │
                       ▼
            detecção → patch → reteste
                       │
                       ▼
                    relatório
```

O MVP considera Python, Typer, Pydantic, pytest e Docker Compose. Pydantic e
PyYAML já sustentam o manifest experimental; Typer e o runtime continuam
planejados. JSON estruturado será o ponto de partida para eventos; Parquet e
DuckDB serão avaliados. Podman rootless é uma meta de compatibilidade, não uma
garantia atual. Decisões e limites estão em
[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Validar o manifest experimental

O código atual exige Python 3.11 ou superior. Em um clone de desenvolvimento:

```bash
python -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m pytest
```

O exemplo completo, o JSON Schema e a API de carregamento estão documentados em
[docs/SCENARIO_FORMAT.md](docs/SCENARIO_FORMAT.md). A validação é somente leitura
e ainda não substitui o futuro preflight da definição Compose.

## Primeiro cenário: Operação Eclipse

O primeiro cenário planejado simulará autenticação fraca, password spraying contra contas fictícias, falha de controle de acesso e exportação anormal de dados falsos. A versão corrigida deverá aplicar rate limiting, corrigir autorização e melhorar logging; o mesmo ataque deverá falhar enquanto logins legítimos continuam funcionando.

Isso é planejamento para uma fase futura. Nenhum ataque executável foi incluído na fundação.

## Segurança e limitações

O projeto é educacional e experimental:

- use apenas em ambientes locais e autorizados;
- nunca ataque sistemas externos;
- não use dados, contas ou credenciais reais;
- o projeto não executará malware real;
- containers reduzem riscos operacionais, mas não são isolamento suficiente para malware ou exploits de kernel;
- cenários devem usar rede interna sem egress, usuário não root, capabilities removidas, limites de recursos e cleanup verificável.

Leia o [SECURITY.md](SECURITY.md), o [threat model](docs/THREAT_MODEL.md) e a [política de uso aceitável](docs/COMMUNITY.md). Vulnerabilidades do próprio K0Proof devem ser relatadas de forma privada, nunca em uma issue pública.

## Roadmap

O plano incremental está em [PLANS.md](PLANS.md):

1. fundação do projeto;
2. schema e validação do manifest;
3. CLI e ciclo de vida;
4. Operação Eclipse;
5. telemetria local;
6. detecção;
7. patch e reteste;
8. mutation testing.

O [milestone v0.1](https://github.com/k0sec-br/K0Proof/milestone/1) acompanha a fundação. O GitHub Project público ainda depende de permissão adicional; o estado verificado e a configuração planejada estão em [docs/GITHUB_SETUP.md](docs/GITHUB_SETUP.md).

## Como participar

O K0Proof está sendo construído de forma aberta pela comunidade. Você não precisa ser especialista em cibersegurança para contribuir. Existem tarefas de programação, documentação, tradução, testes, pesquisa e produção de conteúdo educacional.

Você pode:

- testar instruções e relatar problemas;
- melhorar ou traduzir documentação;
- escrever exercícios e controles benignos;
- propor Scenario Packs e regras Sigma;
- revisar pull requests e ajudar iniciantes;
- participar das [Discussions](https://github.com/k0sec-br/K0Proof/discussions);
- escolher uma [issue aberta](https://github.com/k0sec-br/K0Proof/issues);
- procurar uma [good first issue](https://github.com/k0sec-br/K0Proof/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22);
- compartilhar o projeto e adicionar uma estrela ao repositório.

Antes de contribuir, leia o [guia de contribuição](CONTRIBUTING.md), o [Código de Conduta](CODE_OF_CONDUCT.md) e o [fluxo de desenvolvimento](docs/DEVELOPMENT_WORKFLOW.md). Ideias abertas pertencem às Discussions; tarefas acionáveis devem virar issues.

## Comunidade K0Sec

A K0Sec reúne estudantes, iniciantes, desenvolvedores e profissionais interessados em segurança ofensiva e defensiva, AppSec, redes, Linux, infraestrutura, programação, OSINT, CTFs e resposta a incidentes.

- [Organização K0Sec no GitHub](https://github.com/k0sec-br)
- [Governança do K0Proof](GOVERNANCE.md)
- [Comunidade e reconhecimento](docs/COMMUNITY.md)

O link oficial do Discord será adicionado somente após confirmação pública; nenhum endereço social foi presumido.

## Licença e reconhecimento

K0Proof é distribuído sob a [Apache License 2.0](LICENSE). Contribuições técnicas e não técnicas serão reconhecidas no histórico, changelog e futuras releases.

Este projeto aprende com ecossistemas abertos como MITRE ATT&CK e D3FEND, Attack Flow, Sigma, OCSF, OWASP e NICE. A combinação proposta é diferenciada, mas não é apresentada como comprovadamente inédita.
