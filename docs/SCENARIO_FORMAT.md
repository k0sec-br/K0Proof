# Formato de cenário

**Status:** contrato experimental `0.1`; sujeito a mudanças incompatíveis antes
de uma versão estável

O Scenario Manifest descreve a intenção revisável de um laboratório K0Proof. Sua
validação é somente leitura: ela não inicia containers, não executa emulação e
não acessa a rede. A decisão arquitetural está no
[ADR 0004](adr/0004-experimental-scenario-manifest.md).

## Fontes de verdade

- modelo executável: [`src/k0proof/manifest/models.py`](../src/k0proof/manifest/models.py);
- JSON Schema gerado: [`schema/manifest-v0.1.json`](../schema/manifest-v0.1.json);
- exemplo completo:
  [`examples/manifests/manifest-v0.1.example.yml`](../examples/manifests/manifest-v0.1.example.yml);
- exemplo rejeitado:
  [`examples/manifests/manifest-v0.1.invalid.yml`](../examples/manifests/manifest-v0.1.invalid.yml).

O modelo Pydantic é a fonte primária. O JSON Schema deve ser regenerado e
revisado sempre que o modelo mudar.

## Estrutura esperada do pack

```text
scenarios/<scenario-id>/
├── manifest.yml
├── lab/
├── emulation/
├── detections/
├── telemetry/
├── ground-truth/
├── remediation/
├── benign-controls/
├── lesson/
└── tests/
```

O manifest pode referenciar arquivos nas áreas necessárias ao contrato. A
existência desses arquivos e o confinamento na raiz do pack são verificados pelo
loader. A semântica interna de Compose, emulação, telemetria, Sigma, ground truth
e controles será validada pelas respectivas fases; aceitar um path não torna o
conteúdo do arquivo confiável ou executável.

## Campos de nível superior

Todos os campos abaixo são obrigatórios. Campos desconhecidos são rejeitados em
qualquer seção.

| Campo | Contrato `0.1` |
| --- | --- |
| `schema_version` | valor literal `"0.1"` |
| `scenario_version` | versão `MAJOR.MINOR.PATCH` do conteúdo |
| `id` | ID estável em kebab-case |
| `name`, `description` | texto de uma linha |
| `license` | identificador de licença |
| `authors` | uma ou mais entradas com `name` |
| `difficulty` | `beginner`, `intermediate` ou `advanced` |
| `prerequisites` | lista, que pode ser vazia |
| `runtime` | engine, definição, timeouts e política offline |
| `networks`, `volumes`, `services` | topologia permitida |
| `versions` | build targets vulnerável e corrigido |
| `seed` | exigência e versão do gerador |
| `resources` | limites obrigatórios |
| `security` | valores seguros obrigatórios |
| `emulation` | definições estruturadas e alvos internos |
| `telemetry` | fontes declaradas |
| `detections` | regras Sigma e fontes usadas |
| `ground_truth` | definição separada e não visível |
| `benign_controls` | definições e alvos legítimos |
| `assertions` | critérios obrigatórios de regressão |
| `mappings` | ATT&CK, D3FEND, OWASP e referências HTTPS |

IDs usam letras minúsculas, números e hífens, começam por letra e possuem entre
2 e 64 caracteres. Nomes Compose também podem usar `_`. Versões usam três
componentes numéricos sem prefixo `v`.

## Runtime e topologia

`runtime` aceita somente:

```yaml
runtime:
  engine: compose
  definition: lab/compose.yml
  total_timeout_seconds: 600
  step_timeout_seconds: 60
  egress: denied
  image_pull: never
```

O timeout de etapa não pode exceder o timeout total. Cada rede deve ter
`internal: true`; cada volume deve ter `ephemeral: true` e tamanho máximo
explícito. Serviços referenciam IDs conhecidos de redes e volumes, indicam um
papel documentado e exigem health check. Os papéis aceitos são `attacker`,
`application`, `proxy`, `database`, `activity` e `collector`.

O manifest não substitui a validação da definição Compose. O futuro preflight
deverá provar que o arquivo implementa exatamente as restrições declaradas.

## Versões e seed

As versões vulnerável e corrigida devem apontar para o mesmo serviço e para
build targets diferentes:

```yaml
versions:
  vulnerable:
    service: application
    build_target: vulnerable
  patched:
    service: application
    build_target: patched

seed:
  required: true
  generator_version: "0.1.0"
```

As três dimensões não são intercambiáveis:

- `schema_version` controla o formato do manifest;
- `scenario_version` controla o conteúdo do Scenario Pack;
- `seed.generator_version` controla o algoritmo que deriva dados e ações.

## Limites globais

O cenário pode reduzir os tetos, mas não omitir ou ultrapassar nenhum deles.

| Limite | Intervalo aceito |
| --- | --- |
| manifest YAML | até 262.144 bytes |
| `total_timeout_seconds` | 1–1.800 |
| `step_timeout_seconds` | 1–300 |
| `max_memory_megabytes` | 128–6.144 |
| `max_cpus` | maior que 0 e até 4 |
| `max_processes` | 16–512 |
| `max_disk_megabytes` | 64–4.096 |
| `max_log_megabytes` | 1–512 |
| volume `max_size_megabytes` | 1–4.096 |
| emulação `max_attempts` | 1–100 |

Inteiros são validados sem coerção de strings ou floats. Valores booleanos
precisam ser `true` ou `false`; `0`, `1` e strings parecidas são rejeitados.

## Política de segurança

O bloco completo é obrigatório:

```yaml
security:
  privileged: false
  root_user: false
  docker_socket: false
  host_paths: []
  devices: []
  published_host: 127.0.0.1
  no_new_privileges: true
  read_only_root_filesystem: true
  capabilities_drop:
    - ALL
  capabilities_add: []
```

Não existe opção no schema `0.1` para liberar egress, publicar em interfaces
externas, adicionar capabilities, usar device, montar path do host ou Docker
socket, executar como root ou usar modo privilegiado. Exceções exigem revisão do
threat model e uma nova decisão de formato; não podem ser inseridas como campo
desconhecido.

## Emulação, evidência e detecção

Emulações e controles benignos referenciam arquivos relativos e alvos por ID de
serviço. Não aceitam `command`, `shell`, `target_url`, hostname externo,
variáveis de ambiente ou hooks arbitrários.

Fontes de telemetria declaram `service`, `kind` e `definition`. Os tipos aceitos
são `proxy`, `authentication`, `application`, `database` e `network`. A
normalização será definida pela fase de telemetria.

Cada detecção usa `format: sigma`, referencia um arquivo de regra e uma ou mais
fontes de telemetria declaradas. Isso não promete compatibilidade Sigma
completa. Ground truth possui somente um arquivo separado e
`participant_visible: false`; não há campo para ligá-lo à detecção.

## Assertions obrigatórias

Cada manifest precisa conter pelo menos uma assertion de cada tipo:

| Tipo | Alvo válido |
| --- | --- |
| `vulnerable_behavior_succeeds` | ID de emulação |
| `patched_behavior_blocked` | ID de emulação |
| `detection_matches` | ID de detecção |
| `benign_control_no_alert` | ID de controle benigno |
| `legitimate_behavior_preserved` | ID de controle benigno |
| `cleanup_complete` | literal `runtime` |

IDs são únicos por coleção. Referências desconhecidas entre serviços, redes,
volumes, versões, emulações, telemetria, detecções, controles e assertions são
rejeitadas.

## Paths e YAML

Paths do manifest:

- são relativos à raiz do Scenario Pack e têm até 240 caracteres;
- usam `/` e segmentos ASCII formados por letras, números, `.`, `_` e `-`;
- não aceitam path absoluto, segmento vazio, `.` ou `..`, backslash, espaços ou
  prefixo de drive;
- precisam apontar para arquivo regular existente quando a verificação de
  referências estiver ativa;
- não podem escapar da raiz real do pack por symlink.

O loader aceita exatamente um documento YAML UTF-8. Aliases, chaves duplicadas,
tags inseguras, raiz diferente de mapping e arquivos acima do limite são
rejeitados.

## Uso pela API

Instale o projeto localmente e valide um pack:

```python
from k0proof import ManifestError, load_manifest

try:
    manifest = load_manifest("scenarios/operation-eclipse/manifest.yml")
except ManifestError as error:
    print(error)
else:
    print(manifest.id, manifest.scenario_version)
```

Erros de contrato usam `ManifestValidationError.issues`. Cada item possui
`location`, `message` e `code`, por exemplo:

```text
runtime.definition: Value error, must be relative to the Scenario Pack root
```

Erros de leitura e paths usam `ManifestLoadError` e `ManifestPathError`. O
helper `validation_context()` omite o payload bruto que o Pydantic associa aos
erros. Mensagens ainda podem citar identificadores curtos para indicar
referências inválidas e devem ser tratadas como dados não confiáveis ao
renderizar.

## Gerar e validar o JSON Schema

```bash
python scripts/export_manifest_schema.py
pytest tests/manifest/test_schema.py
```

O teste falha se o JSON Schema versionado divergir do modelo. A versão `0.1`
continua experimental: não há compromisso de migração automática nem
compatibilidade com manifests futuros.

## Referências

- [Compose Specification](https://docs.docker.com/reference/compose-file/)
- [Sigma Rules Specification](https://github.com/SigmaHQ/sigma-specification/blob/main/specification/sigma-rules-specification.md)
- [OCSF Schema](https://github.com/ocsf/ocsf-schema)
- [MITRE ATT&CK](https://attack.mitre.org/)
- [MITRE D3FEND](https://d3fend.mitre.org/)
