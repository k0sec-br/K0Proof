# Glossário

Termos são explicados em linguagem simples e no contexto do K0Proof.

## ADR

Architecture Decision Record. Documento curto que registra uma decisão arquitetural, seu contexto, alternativas e consequências.

## Branch

Linha de desenvolvimento no Git. `develop` recebe o trabalho aprovado; `main` será reservada a versões estáveis.

## CI

Continuous Integration. Automação que valida mudanças, por exemplo executando testes e lint em uma pull request.

## Container

Processo isolado com filesystem e configuração próprios que compartilha o kernel do host. É mais leve que uma VM, mas não é uma barreira suficiente para malware ou exploit de kernel.

## Detecção

Regra ou lógica que encontra um comportamento relevante na telemetria. Não pode consultar ground truth.

## Emulação

Reprodução controlada de um comportamento ofensivo sem precisar usar malware ou ferramenta perigosa real.

## Falso positivo

Quando uma detecção classifica atividade legítima como suspeita ou maliciosa.

## Ground truth

Resposta verdadeira e separada do exercício: ações, identidades, horários e evidências esperadas. Participantes e detecções não devem recebê-la indevidamente.

## Imagem

Pacote imutável usado para criar containers. Contém aplicação, runtime e arquivos necessários.

## Label

Rótulo do GitHub usado para classificar issues e pull requests por tipo, área, dificuldade, estado ou prioridade.

## Log

Registro produzido por um sistema sobre algo que aconteceu. Logs são uma fonte de telemetria.

## Manifest

Arquivo YAML que descreve identidade, runtime, serviços, ações, limites e critérios de um Scenario Pack.

## Milestone

Agrupamento de issues no GitHub para acompanhar um objetivo verificável, sem necessariamente definir uma data.

## Normalização

Conversão de campos diferentes para uma estrutura comum, preservando a origem. Por exemplo, `remote_addr` e `sourceIp` podem virar `source.ip`.

## Observabilidade

Capacidade de entender o estado e o comportamento de um sistema por sinais como logs, métricas e traces.

## Orquestração

Coordenação da ordem, dependências, saúde, timeout e cleanup de vários serviços e etapas.

## Patch

Mudança que corrige uma vulnerabilidade ou outro defeito. No K0Proof, também deve preservar comportamento legítimo.

## Pull request

Pedido público para revisar e integrar mudanças de uma branch em outra. Mudanças comuns apontam para `develop`.

## Runner

Futuro motor do K0Proof que validará o cenário, controlará o laboratório, coletará evidências, executará reteste e limpará recursos.

## Seed

Número usado para reproduzir escolhas pseudoaleatórias. A mesma seed deve gerar as mesmas entradas relevantes e resultados esperados.

## Tag

Referência Git usada para marcar uma versão lançada, como `v0.1.0`. Não é o mesmo que label e não classifica trabalho cotidiano.

## Telemetria

Rastros gerados durante a execução, como falhas de login, consultas, processos e conexões.
