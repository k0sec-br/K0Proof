# AGENTS.md

Antes de alterar o K0Proof:

1. Leia `docs/PRODUCT_SPEC.md`, `docs/ARCHITECTURE.md`, `docs/THREAT_MODEL.md` e os ADRs relevantes.
2. Trabalhe a partir de uma issue com critérios de aceitação e confirme que sua branch parte de `develop`.
3. Preserve os limites de segurança, o escopo do MVP e a separação entre cenário estático e runtime efêmero.
4. Não acesse alvos externos, dados reais, diretórios pessoais, o Docker socket ou segredos.
5. Execute as validações adequadas, revise o diff e atualize a documentação afetada.
6. Envie mudanças por pull request para `develop`; não faça push direto nem crie tags ou releases.

Consulte `CONTRIBUTING.md` e `docs/DEVELOPMENT_WORKFLOW.md` para o fluxo completo. Não amplie o escopo silenciosamente.
