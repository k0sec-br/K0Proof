# ADR 0001: Containers first

- **Status:** accepted for MVP planning
- **Date:** 2026-07-23

## Contexto

K0Proof precisa criar laboratórios reproduzíveis em computadores comuns, com instalação e consumo de recursos menores que uma infraestrutura baseada em VMs. O primeiro cenário envolve aplicação web, banco, autenticação e logs em Linux.

## Decisão

O MVP será desenhado primeiro para containers locais, com Docker Compose como runtime inicial e avaliação de Podman rootless. VMs não serão implementadas no MVP.

Todos os cenários deverão obedecer ao [threat model](../THREAT_MODEL.md). Containers não serão usados para malware, exploits de kernel, Windows completo ou Active Directory.

## Consequências

### Positivas

- menor consumo e tempo de inicialização;
- arquivos declarativos conhecidos por contribuidores;
- serviços, redes e volumes reproduzíveis;
- bom ajuste ao primeiro cenário web.

### Negativas

- kernel compartilhado limita isolamento;
- diferenças Docker/Podman e host exigem testes;
- alguns casos de telemetria e sistemas operacionais ficam fora do escopo;
- controles de rede e recursos precisam ser verificados, não presumidos.

## Alternativas

- **VMs desde o início:** isolamento e fidelidade maiores, porém custo e complexidade incompatíveis com o MVP.
- **Kubernetes:** flexível, mas adiciona peso e barreira de entrada sem necessidade atual.
- **Cloud gerenciada:** facilita escala, mas introduz custo, credenciais e dependência externa.

## Referências

- [Docker Compose](https://docs.docker.com/compose/)
- [Docker rootless mode](https://docs.docker.com/engine/security/rootless/)
