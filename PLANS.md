# Planos

Este roadmap orienta o trabalho público; não é uma promessa de prazo. Cada fase será detalhada em issues, e mudanças arquiteturais relevantes serão registradas em ADRs.

## Fase 0 — Fundação

Governança, documentação, repositório, segurança inicial, templates, labels, milestones, branches, Discussions e backlog público.

**Conclusão:** fundação validada em `develop`; configurações remotas aplicadas ou bloqueios documentados; nenhum código de produção.

## Fase 1 — Schema

Discutir e implementar o modelo Pydantic do manifest, validação, mensagens de erro, exemplos e testes.

**Estado:** contrato experimental `0.1`, ADR, JSON Schema e testes implementados;
revisão e merge da pull request são o gate de conclusão. O formato ainda pode
mudar de maneira incompatível antes de uma versão estável.

## Fase 2 — CLI e ciclo de vida

Criar CLI mínima e segura para validar, iniciar, consultar, parar e limpar ambientes. Definir seed, health checks, timeouts e recuperação após falhas.

## Fase 3 — Operação Eclipse

Construir o primeiro Scenario Pack com aplicação e dados fictícios, versões vulnerável e corrigida, emulação segura e atividade benigna.

## Fase 4 — Telemetria

Preservar logs brutos, normalizar eventos, montar timeline e manter ground truth separado. Avaliar JSON estruturado, Parquet e DuckDB com medições reais.

## Fase 5 — Detecção

Definir e testar um subconjunto explícito de Sigma e um adaptador local. Medir resultados contra atividade maliciosa simulada e controles benignos sem consultar ground truth.

## Fase 6 — Patch e reteste

Executar o mesmo comportamento com a mesma seed contra a versão corrigida, comprovar bloqueio e validar operações legítimas. Gerar relatório reproduzível.

## Fase 7 — Mutation testing

Variar atributos seguros mantendo a equivalência do comportamento, medir cobertura de detecção e falsos positivos e definir a Detection Mutation Score.

## Pós-MVP

Interface web, novos cenários, exportações para SIEM, integrações e avaliação de VMs. Kubernetes, cloud pública, marketplace e serviço multiusuário permanecem fora do MVP.

## Critérios transversais

Cada fase deve:

- respeitar [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md);
- caber no objetivo de hardware de 8 GB para o cenário básico;
- incluir testes proporcionais ao risco;
- atualizar documentação e decisões;
- evitar dependência obrigatória de serviços externos;
- manter contribuições acessíveis a diferentes níveis de experiência.
