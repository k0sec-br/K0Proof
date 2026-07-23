# MVP

## Objetivo

Demonstrar, de forma local e reproduzível, que um comportamento seguro de emulação funciona contra uma aplicação fictícia vulnerável, produz telemetria detectável e deixa de funcionar após um patch, enquanto o fluxo legítimo permanece operacional.

## Entrega mínima

O MVP deverá incluir:

- um manifest validado e documentado;
- CLI mínima para validar, iniciar, consultar, parar e limpar;
- seed registrada e testada;
- runtime Docker Compose com controles do threat model;
- um Scenario Pack “Operação Eclipse”;
- aplicação vulnerável e corrigida construídas da mesma base;
- contas, credenciais e registros inteiramente fictícios;
- emulação de password spraying e falha de acesso confinada ao laboratório;
- atividade benigna comparável;
- logs brutos e eventos JSON normalizados;
- ground truth separado;
- um subconjunto Sigma declarado e testado;
- reteste com a mesma seed;
- relatório de evidência, detecção, falso positivo, patch, comportamento legítimo e cleanup.

## Operação Eclipse

### Estado vulnerável

1. Contas fictícias aceitam autenticação sem rate limiting adequado.
2. A emulação tenta poucas combinações controladas e alcança uma conta predefinida pela seed.
3. Uma falha de autorização permite exportar dados fictícios além do permitido.
4. Proxy, autenticação, aplicação e banco produzem telemetria estruturada.

### Detecção

A regra correlaciona falhas repetidas, login bem-sucedido e exportação anormal em janela definida. Ela não consulta ground truth. Controles benignos incluem erros limitados de senha e exportação autorizada.

### Estado corrigido

- rate limiting interrompe o spraying;
- autorização valida identidade e escopo;
- logging fornece contexto suficiente sem vazar credenciais;
- login legítimo e exportação autorizada continuam funcionando.

## Critérios de sucesso

- repetir a seed reproduz entradas e resultado esperado;
- emulação só alcança serviços do cenário;
- ataque planejado funciona na versão vulnerável;
- evidências esperadas aparecem em logs brutos e normalizados;
- detecção dispara sem ground truth;
- controles benignos do MVP não geram falso positivo;
- ataque falha na versão corrigida;
- comportamento legítimo passa na versão corrigida;
- ambiente cabe na meta de 8 GB, com medição publicada;
- cleanup remove containers, redes e volumes efêmeros;
- relatório distingue falha de teste, bloqueio e sucesso;
- instalação e mensagens de erro são compreensíveis.

## Modos

O modo automático mínimo é requisito. O modo de aprendizagem pode apresentar checkpoints e arquivos de lição simples. Uma experiência de investigação completa pode ficar para a fase seguinte.

## Fora do escopo

- malware, exploits de kernel, Windows ou Active Directory;
- VMs, Kubernetes ou cloud pública;
- SIEM completo ou obrigatório;
- multiusuário, autenticação da plataforma ou deploy público;
- interface React grande;
- marketplace;
- IA obrigatória;
- compatibilidade Sigma completa;
- mutation testing completo;
- mais de um cenário oficial.

## Gates de segurança

Nenhum critério funcional supera [THREAT_MODEL.md](THREAT_MODEL.md). Se o isolamento, os limites ou o cleanup não puderem ser demonstrados, o cenário não atende ao MVP.

## Dependências de decisão

O contrato experimental `0.1` do manifest e suas decisões estão documentados em
[SCENARIO_FORMAT.md](SCENARIO_FORMAT.md) e no
[ADR 0004](adr/0004-experimental-scenario-manifest.md). A revisão e integração
desse contrato são o gate para a CLI e o preflight de Compose. Armazenamento e
detecção dependem de medições e ADRs adicionais. Compatibilidade Podman continua
experimental até haver matriz de testes.
