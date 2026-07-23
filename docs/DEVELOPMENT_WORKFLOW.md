# Fluxo de desenvolvimento

## Regra principal

Toda mudança relevante começa em uma issue e retorna por pull request para `develop`. A criação direta de `develop` na issue de bootstrap foi uma exceção única porque o repositório não possuía commit ou branch.

## Branches

### `develop`

Integra trabalho aprovado destinado à próxima versão. É a branch default. Após o bootstrap, não recebe push direto.

### `main`

Será criada apenas na primeira versão estável. Representará código pronto para distribuição e receberá normalmente apenas promoções de `develop`. Não existe durante a fundação.

### Branch de trabalho

Parta da `develop` atualizada:

```bash
git switch develop
git pull --ff-only origin develop
git switch -c feature/123-short-description
```

Prefixos:

- `feature/123-description`
- `fix/123-description`
- `scenario/123-description`
- `detection/123-description`
- `docs/123-description`
- `refactor/123-description`
- `research/123-description`

## Issues

Use o template adequado. Uma issue acionável deve informar problema, contexto, objetivo, escopo, fora de escopo, critérios, dependências, dificuldade, área, riscos, referências e formas de contribuir quando aplicável.

Vulnerabilidades reais usam [reporte privado](../SECURITY.md), nunca issue pública.

Labels classificam trabalho; tags Git identificam versões lançadas. Não confunda as duas.

## Commits

Use Conventional Commits e mantenha uma alteração lógica por commit:

- `feat:` funcionalidade;
- `fix:` correção;
- `refactor:` melhoria interna;
- `style:` apresentação;
- `docs:` documentação;
- `chore:` manutenção;
- `test:` testes;
- `build:` build e dependências;
- `ci:` automação;
- `perf:` desempenho.

Referencie a issue no corpo do commit quando ajudar o histórico. Não reescreva histórico compartilhado e nunca use force push em branches protegidas.

## Pull requests

- destino: `develop`;
- inclua `Closes #123`;
- explique problema, solução, testes, segurança e documentação;
- mantenha o diff focado;
- responda a revisões e resolva conversas;
- não faça self-merge de implementação.

Promoções para `main` terão checklist de release, aprovação de mantenedor, CI completa, changelog, documentação, revisão de segurança e milestone concluída.

## Validação

Antes de enviar:

1. execute testes e lint disponíveis;
2. valide YAML e manifests;
3. valide Markdown e links locais;
4. revise `git diff --check`;
5. procure segredos e artefatos temporários;
6. confirme branch e remote;
7. verifique impacto em documentação e threat model.

Crie um ambiente Python 3.11 ou superior e instale as dependências fixadas:

```bash
python -m venv .venv
.venv/bin/python -m pip install -e ".[dev]"
```

Os comandos locais obrigatórios para código Python são:

```bash
.venv/bin/python -m pytest
.venv/bin/python -m ruff check src tests scripts
.venv/bin/python -m ruff format --check src tests scripts
.venv/bin/python -m mypy src tests
```

Quando o modelo do manifest mudar, regenere o artefato e confirme que o teste de
paridade passa:

```bash
.venv/bin/python scripts/export_manifest_schema.py
.venv/bin/python -m pytest tests/manifest/test_schema.py
```

As validações de documentação e estrutura continuam sendo:

```bash
ruby -e 'require "yaml"; Dir[".github/**/*.yml"].each { |path| YAML.load_file(path, aliases: false) }'
npx --yes markdownlint-cli2 "**/*.md"
git diff --check
```

O arquivo `requirements-dev.lock` registra o ambiente de validação completo; as
dependências do projeto permanecem declaradas em `pyproject.toml`. Dependências
baixadas não devem ser adicionadas ao repositório. Links locais podem ser
verificados por script read-only. A CI futura fixará Actions por SHA e não
fornecerá segredos a código de PR.

## Segurança durante desenvolvimento

- nunca execute emulação fora do laboratório;
- não use credenciais ou dados reais;
- não monte Docker socket, home ou devices;
- não teste malware ou kernel exploits;
- interrompa se o comportamento alcançar host ou rede externa;
- trate logs e manifests de contribuição como dados não confiáveis;
- siga [THREAT_MODEL.md](THREAT_MODEL.md).

## Releases

Semantic Versioning começará quando houver software utilizável. Tags serão criadas somente em `main`, após validação. Não crie tag ou release para milestones, issues ou commits cotidianos.

## Atualização pública

Após merge, atualize issue e Project quando disponível. Decisões relevantes devem permanecer em issue, ADR, documento ou PR, não apenas em chat privado.
