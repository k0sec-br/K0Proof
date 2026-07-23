# Política de segurança

## Estado do projeto

K0Proof está em desenvolvimento inicial e não possui uma versão suportada para produção. Mesmo assim, tratamos falhas no próprio projeto, em seus cenários e em sua cadeia de desenvolvimento com responsabilidade.

## Reporte privado

Não abra issue, Discussion ou pull request pública para uma vulnerabilidade real.

Use o recurso **Report a vulnerability** na aba Security do repositório:

<https://github.com/k0sec-br/K0Proof/security/advisories/new>

Se o recurso não estiver disponível, entre em contato privadamente com um mantenedor listado em [GOVERNANCE.md](GOVERNANCE.md) e compartilhe apenas o mínimo necessário até um canal seguro ser combinado. Não envie exploits funcionais a canais públicos.

Inclua, quando possível:

- descrição e impacto;
- componente, commit ou configuração afetada;
- pré-condições;
- passos mínimos e seguros para reprodução;
- evidências sem dados pessoais ou segredos;
- mitigação sugerida;
- forma de contato para acompanhamento.

Confirmaremos o recebimento quando houver disponibilidade de mantenedores, avaliaremos severidade e coordenaremos correção e divulgação. Como o projeto é comunitário e inicial, não prometemos um SLA fixo; manteremos a pessoa relatora informada.

## Escopo

São relevantes:

- escape do limite do laboratório;
- egress inesperado ou acesso a alvos externos;
- montagem indevida do host, Docker socket ou diretórios pessoais;
- exposição de segredos;
- execução privilegiada não documentada;
- falha de cleanup com impacto no host;
- manipulação de manifest que execute ações fora do cenário;
- comprometimento da cadeia de contribuição ou automação.

Uma vulnerabilidade proposital, confinada e documentada em um Scenario Pack não é uma falha do K0Proof. Se ela puder afetar o host ou terceiros, o caso passa a ser uma vulnerabilidade real e deve ser reportado privadamente.

## Regras para pesquisa

- Trabalhe apenas em ambiente próprio e autorizado.
- Não acesse dados de terceiros.
- Não persista, exfiltre ou destrua dados.
- Não use engenharia social, negação de serviço ou malware.
- Interrompa o teste se houver risco ao host ou a terceiros.
- Dê tempo razoável para correção coordenada.

## Segredos

Nunca inclua credenciais reais, tokens, chaves ou `.env` em relatos, testes ou commits. Revogue imediatamente qualquer segredo exposto e informe os mantenedores em privado.

O modelo completo de ameaças está em [docs/THREAT_MODEL.md](docs/THREAT_MODEL.md).
