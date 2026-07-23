# Como contribuir

Obrigado por ajudar a construir o K0Proof. Contribuições técnicas e não técnicas são bem-vindas, inclusive documentação, tradução, testes de instalação, pesquisa, material didático, controles benignos, detecções e código.

## Antes de começar

1. Leia o [Código de Conduta](CODE_OF_CONDUCT.md), o [threat model](docs/THREAT_MODEL.md) e o [MVP](docs/MVP.md).
2. Procure uma [issue existente](https://github.com/k0sec-br/K0Proof/issues).
3. Use [Discussions](https://github.com/k0sec-br/K0Proof/discussions) para uma ideia ainda aberta.
4. Nunca relate publicamente uma vulnerabilidade real do K0Proof; siga o [SECURITY.md](SECURITY.md).
5. Peça contexto na issue se os critérios de aceitação não estiverem claros.

## Fluxo de trabalho

Toda mudança relevante deve estar ligada a uma issue. Após a issue estar pronta:

```bash
git switch develop
git pull --ff-only origin develop
git switch -c docs/123-descricao-curta
```

Prefixos aceitos: `feature/`, `fix/`, `scenario/`, `detection/`, `docs/`, `refactor/` e `research/`. O número é o da issue.

Faça commits pequenos no padrão Conventional Commits, por exemplo:

```text
docs: clarify Scenario Pack safety requirements
feat: add manifest schema validation
fix: ensure lifecycle cleanup after timeout
```

Abra a pull request para `develop`, inclua `Closes #123`, preencha o template e deixe a revisão e o merge para outra pessoa. A branch `main` será reservada a versões estáveis.

## Qualidade e segurança

- Use inglês em código, identificadores, APIs e nomes de pacotes.
- Preserve nomes de arquivos web e assets em kebab-case.
- Mantenha funções pequenas, responsabilidades separadas e testes próximos do comportamento.
- Não inclua chaves, tokens, `.env`, dados pessoais, credenciais reais ou artefatos temporários.
- Não execute emulação contra sistemas externos.
- Não monte o Docker socket ou diretórios pessoais.
- Cenários devem ser determinísticos por seed, limitados por tempo e recursos e seguros por padrão.
- TODOs relevantes devem apontar para uma issue.

Para alterações Python, prepare o ambiente e execute as validações:

```bash
python -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
.venv/bin/python -m pytest
.venv/bin/python -m ruff check src tests scripts
.venv/bin/python -m ruff format --check src tests scripts
.venv/bin/python -m mypy src tests
```

Mudanças no modelo do manifest também devem executar
`.venv/bin/python scripts/export_manifest_schema.py` e versionar o JSON Schema
resultante. Valide Markdown, YAML e links locais conforme
[docs/DEVELOPMENT_WORKFLOW.md](docs/DEVELOPMENT_WORKFLOW.md).

## Tipos de contribuição

### Iniciante

Documentação, traduções, glossário, testes de instalação, perguntas, exercícios, controles benignos e relatos de bugs.

### Intermediário

CLI, schemas, testes, coletores, aplicações fictícias, patches e Scenario Packs.

### Avançado

Emulação segura, detecção, normalização, isolamento, threat modeling e arquitetura.

O rótulo `good first issue` será usado apenas quando a tarefa estiver autocontida e tiver orientação suficiente.

## Revisão

Revisores verificam:

- vínculo com a issue e escopo;
- critérios de aceitação;
- testes e documentação;
- impacto no threat model;
- ausência de dados reais e segredos;
- cleanup, isolamento e limites;
- compatibilidade declarada sem promessas não testadas.

Respeitamos autoria e reconhecemos contribuições técnicas e não técnicas no histórico e nas futuras notas de versão.
