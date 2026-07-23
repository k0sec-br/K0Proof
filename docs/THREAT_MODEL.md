# Threat model

**Status:** baseline ativa; controles do manifest `0.1` implementados
**Método:** análise de ativos, limites de confiança, ameaças e controles; revisão obrigatória a cada mudança de runtime

## Objetivo de segurança

Permitir exercícios locais com conteúdo propositalmente vulnerável sem transformar o K0Proof em caminho para afetar host, rede externa, dados reais, segredos ou terceiros.

## Premissas

- a pessoa controla o host e autorizou o laboratório local;
- o container engine e o sistema operacional estão atualizados e corretamente configurados;
- Scenario Packs oficiais passaram por revisão;
- containers compartilham o kernel do host e não são uma fronteira adequada para malware ou exploits de kernel;
- o MVP não executa código arbitrário obtido da internet;
- proteção perfeita contra administrador malicioso do host está fora do escopo.

## Ativos

- host, kernel, filesystem e rede da pessoa;
- Docker/Podman daemon e socket;
- código e integridade dos Scenario Packs;
- logs, ground truth e relatórios;
- credenciais do desenvolvedor e segredos de CI;
- repositório, branches, releases e cadeia de dependências;
- confiança da comunidade e segurança de terceiros.

## Atores

- participante bem-intencionado que erra uma configuração;
- autor de contribuição insegura ou comprometida;
- dependência ou imagem comprometida;
- conteúdo malicioso inserido em manifest, logs ou artefatos;
- atacante que obtém acesso ao serviço local exposto;
- processo do cenário que tenta sair do ambiente.

## Limites de confiança

```text
Internet (não confiável)
         ✕ egress proibido
Host ─────────────── Container engine
 │                         │
 │ localhost explícito     │ limite não absoluto
 ▼                         ▼
Runner confiável ──> rede interna do cenário
                          │
              serviços vulneráveis e emulação
                          │
                   logs não confiáveis
```

Manifest, imagens, logs, nomes de arquivos e contribuição externa são entradas não confiáveis. Ground truth é sensível à integridade do exercício, mas não contém dados reais.

## Ameaças e controles

### Acesso externo acidental

**Ameaça:** emulação alcança internet, LAN, host ou alvo informado pelo usuário.

**Controles:** rede Compose interna; allowlist de destinos por identidade de serviço; rejeição de URLs/IPs externos; portas apenas em `127.0.0.1`; teste explícito de ausência de egress; nenhuma opção de alvo arbitrário no MVP.

### Comprometimento do host

**Ameaça:** container privilegiado, capability excessiva, montagem perigosa ou escape.

**Controles:** nenhum container privilegiado; `cap_drop: [ALL]`; usuário não root; `no-new-privileges`; filesystem read-only quando possível; seccomp padrão; nenhum Docker socket, device, diretório pessoal ou bind mount fora da execução; rootless recomendado. Exploits de kernel e malware são proibidos.

### Exaustão de recursos

**Ameaça:** loops, fork bombs, volume ilimitado ou logs excessivos afetam o host.

**Controles:** limites de CPU, memória, processos, disco e tamanho de logs; timeouts por etapa e global; health checks; cleanup e mecanismo de parada de emergência.

### Persistência indesejada

**Ameaça:** containers, redes, volumes ou processos permanecem após erro.

**Controles:** IDs e labels por execução; cleanup idempotente em caminho de sucesso e falha; comando de recuperação; testes de interrupção; volumes efêmeros por padrão; relatório que indique cleanup incompleto.

### Exposição de segredos ou dados

**Ameaça:** CI, host ou contribuidores fornecem credenciais e dados reais ao cenário.

**Controles:** nenhuma necessidade de segredo em PR; ambientes sem `.env` versionado; dados exclusivamente fictícios; varredura de diff; logs com redaction futura; permissões mínimas de workflow; forks não recebem segredos.

### Manifest ou caminho malicioso

**Ameaça:** traversal, command injection, YAML inseguro ou referência fora do pack.

**Controles:** o manifest `0.1` usa loader seguro, schema fechado, limite de
256 KiB, um único documento YAML e rejeição de aliases e chaves duplicadas; não
aceita shell, hooks ou alvos externos; paths relativos são validados e resolvidos
dentro da raiz real do pack, inclusive após symlinks; a validação não cria
recursos. A semântica dos arquivos referenciados e sua aplicação pelo runtime
continuam sendo limites não confiáveis até o preflight.

### Supply chain

**Ameaça:** dependência, imagem ou GitHub Action comprometida.

**Controles:** versões fixadas; hashes/digests quando prático; lockfiles; revisão e atualização controlada; Actions fixadas por SHA quando forem adicionadas; geração de artefatos sem credenciais; proveniência futura. Nenhuma automação externa é adicionada nesta fundação.

### Engano da detecção

**Ameaça:** regra consulta ground truth, campo artificial ou valores fixos e apresenta sucesso falso.

**Controles:** separação física/lógica de ground truth; entrada de detecção limitada aos eventos; ausência de `malicious: true`; controles benignos; mutation testing futuro; relatório de pontos cegos.

### Confusão de versão vulnerável e corrigida

**Ameaça:** execução usa imagem errada ou patch não preserva comportamento legítimo.

**Controles:** identificadores imutáveis, origem comum documentada, health checks, teste negativo do ataque e teste positivo do uso legítimo; versão registrada no relatório.

### Serviços locais expostos

**Ameaça:** outro dispositivo ou processo acessa o laboratório.

**Controles:** não publicar portas desnecessárias; bind explícito em loopback; portas dinâmicas; tokens fictícios; duração curta; aviso quando firewall/local runtime não sustentar a garantia.

### Logs e relatórios maliciosos

**Ameaça:** escape de terminal, fórmula de planilha, path injection ou HTML/script em exportações.

**Controles:** tratar logs como dados; escapar renderização; não executar conteúdo; neutralizar fórmulas em formatos tabulares; filenames gerados pelo sistema; limites de tamanho.

## Requisitos inegociáveis

- sem alvos externos, malware real, credenciais reais ou dados pessoais;
- sem egress durante o cenário;
- sem containers privilegiados, Docker socket ou diretórios pessoais;
- usuário não root, capabilities removidas e recursos limitados;
- portas somente em localhost;
- timeout e cleanup confiáveis;
- imagens e dependências versionadas;
- nenhum segredo em testes de PR;
- código não confiável nunca executa com segredo da organização.

Uma proposta que viole esses requisitos deve ser rejeitada ou precedida por revisão explícita do threat model e decisão de mantenedores. Containers continuam insuficientes para conteúdo de alto risco.

## Validação implementada e futura

Implementado no contrato `0.1`:

- schema fechado e versionado;
- limites globais obrigatórios no manifest;
- política declarativa sem privilégio, root, Docker socket, host paths, devices,
  capabilities adicionadas, egress ou publicação externa;
- paths confinados ao pack;
- referências cruzadas e tipos de assertions;
- parsing YAML defensivo sem efeitos de runtime.

Ainda depende do Runner e de cenários executáveis:

- teste automatizado de configuração Compose;
- teste de egress negativo;
- inspeção de mounts, capabilities, usuário e portas;
- interrupção forçada em cada etapa e verificação de cleanup;
- limites de CPU, memória, PIDs e logs;
- fuzzing de manifest e paths;
- teste de ausência de ground truth no processo de detecção;
- threat modeling por Scenario Pack.

## Riscos residuais

- falha no kernel ou runtime pode quebrar isolamento;
- diferenças entre sistemas operacionais e engines podem reduzir garantias;
- bloqueio de egress depende da topologia completa do cenário;
- dependências podem ser comprometidas apesar de pinning e revisão;
- cleanup não pode remover efeitos fora dos recursos que o Runner controla;
- laboratório local ainda pode ser acessado por processos do próprio host.

Esses riscos devem aparecer nos avisos de execução e nos relatórios.

## Resposta a incidentes

Interrompa o cenário, desconecte o runtime da rede se necessário, preserve evidências mínimas sem segredos, execute cleanup, revogue credenciais potencialmente expostas e reporte privadamente conforme [../SECURITY.md](../SECURITY.md).

## Referências

- [Docker rootless mode](https://docs.docker.com/engine/security/rootless/)
- [Docker Compose networking](https://docs.docker.com/compose/how-tos/networking/)
- [Docker Compose service controls](https://docs.docker.com/reference/compose-file/services/)
