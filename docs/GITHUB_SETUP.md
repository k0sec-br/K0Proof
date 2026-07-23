# Configuração do GitHub

**Última verificação:** 2026-07-23
**Repositório:** `k0sec-br/K0Proof`

Este documento distingue estado aplicado de configuração planejada. Confirme novamente pela API antes de assumir que uma configuração continua ativa.

## Estado verificado no bootstrap

| Item | Estado |
| --- | --- |
| Visibilidade | pública |
| Permissão do operador | admin |
| Repositório antes do bootstrap | vazio, sem refs |
| Issues | habilitadas |
| Discussions | habilitadas via API |
| Projects no repositório | habilitados |
| GitHub Project v2 | bloqueado por falta de escopos do token |
| Branch inicial planejada | `develop` |
| `main` | não criar na fundação |
| Tags e releases | não criar na fundação |
| Milestone v0.1 | criada |
| Issue de bootstrap | criada como #1 |

O remote local deve ser exatamente:

```text
https://github.com/k0sec-br/K0Proof.git
```

## Project público

A tentativa via GitHub CLI foi bloqueada porque o token autenticado não possui `project` e `read:project`. Não foi solicitado novo escopo automaticamente.

Quando um administrador decidir conceder os escopos, execute:

```bash
gh auth refresh -s project,read:project
gh project create --owner k0sec-br --title "K0Proof Roadmap"
gh project edit <number> --owner k0sec-br --visibility PUBLIC \
  --description "Public roadmap for the K0Proof open source project."
gh project link <number> --owner k0sec-br --repo K0Proof
```

Configure o campo `Status` com:

1. Ideas
2. Backlog
3. Ready
4. In progress
5. In review
6. Merged into develop
7. Released

Adicione as issues do backlog e use automações com cuidado. `Merged into develop` não significa `Released`.

## Proteção de `develop`

Aplicar após o primeiro push excepcional:

- pull request obrigatória;
- uma aprovação;
- conversas resolvidas;
- force push e exclusão bloqueados;
- CI obrigatória somente após o workflow existir e passar;
- issue relacionada e checklist verificados em revisão.

Não configure um status check inexistente, pois isso bloquearia todas as PRs. Se rulesets ou proteção não estiverem disponíveis no plano/permissão, mantenha o bloqueio documentado.

## Proteção futura de `main`

Somente quando a branch existir:

- sem push direto, force push ou exclusão;
- PR normalmente originada de `develop`;
- aprovação de mantenedor;
- CI completa;
- changelog e documentação;
- revisão de segurança;
- milestone concluída.

## Private vulnerability reporting

Habilite **Security → Private vulnerability reporting** e confirme a disponibilidade de:

<https://github.com/k0sec-br/K0Proof/security/advisories/new>

Se indisponível, atualize [../SECURITY.md](../SECURITY.md) com um contato privado confirmado. Nunca invente endereço de e-mail.

## Labels

Os grupos iniciais são:

- tipo: feature, bug, scenario, detection, documentation, infrastructure, refactor, research, security;
- área: runner, cli, lab, telemetry, detection, storage, ui, community, docs;
- dificuldade: good first issue, beginner, intermediate, advanced;
- estado: needs triage, ready, in progress, blocked, needs review, awaiting release;
- prioridade: critical, high, medium, low.

Evite criar sinônimos. Labels podem ser ajustadas por issue de governança.

## Milestones

- `v0.1 — Project foundation`
- `v0.2 — Operation Eclipse`
- `v0.3 — Detection validation`
- `v0.4 — Investigation and reporting`
- `v1.0 — First stable release`

Não associe datas arbitrárias. Cada milestone precisa de objetivo, escopo e critério de conclusão em sua descrição.

## Checklist de auditoria

```bash
gh repo view k0sec-br/K0Proof \
  --json defaultBranchRef,hasDiscussionsEnabled,isEmpty,viewerPermission,visibility
gh api repos/k0sec-br/K0Proof/branches/develop
gh api repos/k0sec-br/K0Proof/branches/develop/protection
gh api repos/k0sec-br/K0Proof/private-vulnerability-reporting
gh label list --repo k0sec-br/K0Proof
gh api repos/k0sec-br/K0Proof/milestones
gh issue list --repo k0sec-br/K0Proof
gh release list --repo k0sec-br/K0Proof
git ls-remote --heads --tags origin
```

Registre resultados na issue correspondente sem publicar tokens, cabeçalhos ou outros segredos.
