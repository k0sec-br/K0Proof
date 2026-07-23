# ADR 0002: Static scenarios, dynamic runtime

- **Status:** accepted
- **Date:** 2026-07-23

## Contexto

Reprodutibilidade, revisão de segurança e aprendizagem exigem que vulnerabilidade, emulação, detecção, patch e expectativas sejam conhecidas. Ao mesmo tempo, repetir sempre identidades e horários fixos cria regras frágeis e ambientes pouco realistas.

## Decisão

Conteúdo que define o comportamento do cenário será estático e versionado. Recursos de execução e dados fictícios serão dinâmicos, efêmeros e derivados de uma seed quando aplicável.

Vulnerabilidades não serão geradas por IA no runtime. Ground truth será versionado ou derivado de entradas versionadas, mas armazenado separadamente dos logs apresentados e da detecção.

## Consequências

### Positivas

- revisão clara por pull request;
- reprodução de falhas por seed;
- ambientes descartáveis;
- variação futura sem mudar a intenção do cenário;
- redução da chance de detecção “decorar” valores.

### Negativas

- determinismo exige disciplina e versionamento do gerador;
- concorrência e relógio do runtime podem introduzir variação;
- separação de ground truth precisa de controles e testes;
- migrations de manifest precisarão ser planejadas.

## Alternativas

- **Tudo estático:** simples, mas frágil e pouco representativo.
- **Cenário gerado no runtime:** flexível, mas difícil de revisar, reproduzir e proteger.
- **Ambientes persistentes:** aceleram alguns testes, mas acumulam estado e reduzem confiabilidade.
