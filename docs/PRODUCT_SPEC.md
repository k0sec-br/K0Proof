# Especificação do produto

**Status:** visão inicial para discussão

**Fase:** fundação
**Produto:** K0Proof

## Visão

K0Proof será uma plataforma open source para criar, executar, investigar e validar laboratórios reproduzíveis de cibersegurança. Sua hipótese central é que um incidente pode ser representado como um teste de regressão:

```text
ataque seguro
→ evidência
→ investigação
→ detecção
→ correção
→ reteste
→ prova automatizada
```

Cada cenário deverá demonstrar que um comportamento ofensivo funciona apenas na versão propositalmente vulnerável, produz evidências observáveis, pode ser detectado, deixa de funcionar após a correção e não interrompe o uso legítimo.

## Público

- estudantes e pessoas iniciantes;
- desenvolvedores e profissionais de infraestrutura;
- praticantes de Red Team, Blue Team, AppSec e resposta a incidentes;
- autores de detecções e conteúdo educacional;
- pesquisadores e mantenedores de laboratórios;
- participantes locais e remotos da comunidade K0Sec.

O projeto deve oferecer contribuições úteis sem exigir experiência em exploits.

## Problema

Cyber ranges e laboratórios práticos podem exigir recursos altos, cloud, produtos específicos ou instalação complexa. Também é comum separar aplicação vulnerável, emulação, logs, detecção e patch em ferramentas ou exercícios diferentes.

K0Proof não pretende substituir aplicações vulneráveis, emuladores, SIEMs, datasets, formatos de detecção ou schemas de eventos. Pretende conectá-los em um ciclo leve, local, reproduzível e verificável.

## Proposta de valor

1. **Ciclo completo:** vulnerabilidade, comportamento, evidência, detecção, patch e reteste no mesmo cenário.
2. **Reprodutibilidade:** uma seed controla dados e variações relevantes.
3. **Revisabilidade:** vulnerabilidades e critérios são estáticos, versionados e revisados.
4. **Segurança por padrão:** ambiente local, efêmero, limitado e sem egress.
5. **Acessibilidade:** stack conhecida, documentação didática e hardware-alvo de 8 GB.
6. **Neutralidade:** padrões abertos e armazenamento local, sem SIEM obrigatório.
7. **Validação negativa e positiva:** ataques devem falhar após o patch e ações legítimas devem continuar.

A originalidade é tratada como uma combinação diferenciada de ideias existentes, não como uma alegação de ineditismo mundial.

## Conceitos do produto

### Scenario Pack

Pacote versionado contendo manifest, laboratório, emulação, detecções, telemetria, remediação, controles benignos, lição e testes.

### Runner

Futuro motor que valida o pack, cria o ambiente, coordena as etapas, coleta evidências, repete o cenário corrigido, gera o relatório e limpa recursos.

### Seed

Número que permite reproduzir dados fictícios, identidades, intervalos e variações. Repetir uma seed deve repetir entradas relevantes e resultados esperados, dentro das limitações documentadas.

### Ground truth

Registro separado da resposta verdadeira do exercício: ações simuladas, identidades, horários, evidências e técnicas esperadas. Detecções nunca podem consultar esse registro.

### Controles benignos

Ações legítimas semelhantes às ações simuladas, usadas para avaliar falso positivo e preservar comportamento esperado.

## Jornada principal

1. A pessoa seleciona um Scenario Pack e uma seed.
2. O Runner valida manifest e requisitos locais.
3. Um ambiente efêmero e isolado é criado.
4. Dados fictícios e atividade benigna são iniciados.
5. A versão vulnerável recebe a emulação segura.
6. Logs brutos e eventos normalizados são preservados.
7. Detecções são avaliadas sem ground truth.
8. A versão vulnerável é substituída pela corrigida.
9. A mesma emulação e seed são repetidas.
10. A correção e o comportamento legítimo são testados.
11. Um relatório explica resultados e limitações.
12. O ambiente é removido; somente exportações solicitadas permanecem.

## Modos planejados

- **Aprendizagem:** participante executa ações e investiga evidências.
- **Automático:** Runner executa e valida o ciclo para reprodução e CI.
- **Investigação:** participante recebe dados e perguntas sem ground truth imediato.

O MVP priorizará o modo automático mínimo e uma experiência didática simples. Os três modos não são compromisso para a primeira versão.

## Primeiro cenário planejado

“Operação Eclipse” deverá combinar:

- autenticação fraca;
- password spraying contra contas fictícias;
- acesso a uma conta;
- falha de controle de acesso;
- exportação anormal de dados falsos;
- correlação de falhas, login e exportação;
- rate limiting, autorização corrigida e logging melhorado;
- reteste com a mesma seed;
- confirmação de login legítimo.

Consulte [MVP.md](MVP.md). A implementação não faz parte da fundação.

## Requisitos funcionais de longo prazo

- localizar e validar Scenario Packs;
- reproduzir seed;
- controlar ciclo de vida e cleanup;
- preservar evento bruto e normalizado;
- separar ground truth;
- avaliar detecções e controles benignos;
- comparar versões vulnerável e corrigida;
- exportar evidências e relatório;
- relatar limitações e pontos cegos.

## Requisitos não funcionais

- segurança por padrão conforme [THREAT_MODEL.md](THREAT_MODEL.md);
- execução local em poucos minutos para o cenário básico;
- objetivo de compatibilidade com máquinas de 8 GB de RAM;
- ausência de dependências SaaS obrigatórias;
- mensagens de erro orientadas a iniciantes;
- APIs e identificadores em inglês;
- determinismo testável;
- acessibilidade básica da documentação e de interfaces futuras.

## Não objetivos

K0Proof não será, no MVP, malware, scanner externo, SIEM, cyber range empresarial, plataforma multiusuário, serviço de cloud, marketplace, ambiente Windows/AD, sistema de VMs ou interface web grande.

## Métricas futuras

Métricas precisam medir utilidade, não vaidade:

- taxa de reprodução por seed;
- evidências esperadas encontradas;
- detecções disparadas;
- falsos positivos em controles benignos;
- ataque bloqueado na versão corrigida;
- testes legítimos preservados;
- tempo, CPU e memória;
- taxa de cleanup bem-sucedido;
- tarefas assumidas por novos contribuidores e qualidade de revisão.

## Questões abertas

- Qual é o menor manifest capaz de sustentar um cenário completo?
- Qual subconjunto de Sigma tem valor sem criar falsa compatibilidade?
- JSON é suficiente no primeiro cenário antes de Parquet/DuckDB?
- Qual nível de compatibilidade Podman pode ser testado no MVP?
- Como provar ausência de egress de forma portátil?
- Como equilibrar narrativa de aprendizagem e automação de CI?

Essas decisões devem ocorrer em issues e ADRs antes de fechar contratos estáveis.

## Referências

- [MITRE ATT&CK](https://attack.mitre.org/) — conhecimento de táticas e técnicas adversárias.
- [Attack Flow](https://ctid.mitre.org/projects/attack-flow/) — linguagem e tooling para sequências de comportamentos.
- [MITRE D3FEND](https://d3fend.mitre.org/about/) — conhecimento de contramedidas.
- [Sigma Specification](https://github.com/SigmaHQ/sigma-specification) — formato aberto de detecção.
- [OCSF Schema](https://github.com/ocsf/ocsf-schema) — referência para eventos e normalização.
- [OWASP Top 10](https://owasp.org/Top10/) — riscos de aplicações web.
- [NICE Framework](https://www.nist.gov/itl/applied-cybersecurity/nice/nice-framework-resource-center) — linguagem para tarefas, conhecimentos e habilidades.
