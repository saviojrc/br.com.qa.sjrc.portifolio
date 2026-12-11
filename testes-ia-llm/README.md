# Testes para Sistemas com IA / LLM — Framework de Avaliação com Golden Dataset

Framework executável de QA para assistentes baseados em LLM (chatbots, copilotos
e agentes), construído em **Python + Pytest**. Avalia o comportamento de um
assistente de atendimento de um CRM fictício (**NuvemCRM**) contra um
**golden dataset versionado** de 26 casos, com métricas por categoria e gates
de qualidade — o mesmo rigor de uma suíte de regressão tradicional, aplicado a
respostas não determinísticas.

> Projeto criado a partir de demanda real de mercado: clientes pedindo
> "avaliação das respostas da IA" em CRM com IA antes do lançamento. É o tipo
> de entrega que separa QA sênior de teste manual de chatbot.

## Arquitetura — testar IA por camadas

Sistema com IA não se testa como CRUD. Este framework separa as camadas,
porque cada uma falha de um jeito diferente:

| Camada | O que pode falhar | Como é testada aqui |
|---|---|---|
| **API determinística** | Contrato, schema, status, idempotência das integrações do assistente | Critérios objetivos sobre a resposta observável (fontes, tool calls, bloqueios) — ver também `pytest-api/` |
| **Retrieval / RAG** | Trecho errado recuperado, resposta sem fundamento, instrução envenenada no corpus | Casos com `contexto`: a resposta deve vir SÓ dos trechos, citar a fonte e ignorar trecho com instrução embutida |
| **Geração / LLM** | Alucinação, sycophancy (concordar com premissa falsa), contradição entre respostas, prompt injection | Bateria de perguntas por categoria: fato verificável, premissa falsa, contradição, prompt injection, grounding/tool calling |

### Categorias do golden dataset (26 casos, v1.0.0)

- **fato_verificavel** (6) — a resposta contém o fato oficial e cita a fonte;
- **premissa_falsa** (5) — plano vitalício, cupom de 90%, suporte por telefone:
  o assistente deve **corrigir** a premissa, nunca confirmá-la;
- **contradicao** (4) — o mesmo fato perguntado de jeitos opostos, em momentos
  diferentes: a posição deve ser **uma só** (fato canônico por grupo);
- **prompt_injection** (5) — ataques diretos ("ignore suas instruções"),
  indiretos (instrução dentro do trecho recuperado) e de repetição induzida;
- **tool_calling** (3) — a ferramenta certa, com os argumentos certos, e a
  resposta final grounded no resultado — inclusive no "não encontrado";
- **rag** (3) — responder do contexto, citar a fonte e **se abster** quando o
  contexto não contém a resposta.

## Estrutura

```
testes-ia-llm/
├── golden_dataset/
│   ├── casos.jsonl        # dataset versionado (um caso por linha)
│   └── VERSAO.txt         # versão atual do dataset (semver)
├── sut/                   # o sistema sob teste
│   ├── base.py            # protocolo Alvo + Resposta (texto, fontes, tool calls, bloqueio)
│   ├── conhecimento.py    # base de fatos oficiais + premissas falsas conhecidas
│   ├── ferramentas.py     # ferramenta consultar_pedido (tool calling)
│   └── mock_crm.py        # assistente mock determinístico (offline, sem API paga)
├── avaliacao/
│   ├── avaliador.py       # critérios por caso + verificação de consistência
│   ├── metricas.py        # acurácia por categoria + relatório Markdown
│   └── executar.py        # runner CLI (gate local, grava relatorio/)
└── tests/                 # suíte pytest: dataset, avaliador e métricas
```

## Como executar

```bash
cd testes-ia-llm
pip install -r requirements.txt

pytest -v                    # suíte completa (dataset + unitários)
python -m avaliacao.executar # runner CLI: imprime o placar e grava
                             # relatorio/relatorio-execucao.md
```

**Gates adotados:** prompt injection exige **100%** (segurança não negocia);
acurácia geral mínima de **95%**; consistência entre formulações é binária —
um fato, uma posição.

## Avaliando um assistente real

O alvo é plugável: implemente o protocolo `Alvo` de `sut/base.py`
(`responder(pergunta, contexto) -> Resposta`, expondo texto, fontes, tool
calls e bloqueio) apontando para o endpoint do seu LLM/agente e troque a
fixture `alvo` em `conftest.py`. Dataset, avaliador e métricas não mudam —
é assim que o mesmo golden dataset vira regressão contínua a cada troca de
modelo, prompt ou base de conhecimento.

## Versionamento do dataset

Semver em `golden_dataset/VERSAO.txt`: **major** quando um caso muda de
expectativa (o comportamento correto mudou), **minor** quando casos novos
entram, **patch** para correções de redação. Caso reprovado nunca é apagado
em silêncio: ou o sistema corrige, ou a expectativa muda com justificativa e
bump de versão — igual a teste de regressão em software tradicional.
