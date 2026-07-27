# RAG Evaluation Toolkit

> Como saber se o seu sistema RAG realmente funciona — métricas que significam algo, um golden
> dataset que dá para manter e um juiz em que dá para confiar. Documentado primeiro,
> implementado em público.

[![Fase](https://img.shields.io/badge/fase-3%20toolkit-blue)](./ROADMAP.md)
[![ADRs](https://img.shields.io/badge/ADRs-5-green)](./docs/adr)
[![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-lightgrey)](./LICENSE)

Quase todo sistema RAG é avaliado do mesmo jeito: alguém do time faz quinze perguntas, as
respostas parecem razoáveis e o sistema vai para produção. Três meses depois um usuário encontra
uma resposta confiantemente errada, e ninguém sabe dizer se o sistema piorou, se sempre foi
assim, ou se a mudança de prompt da semana passada causou aquilo.

A lacuna não é de ferramenta. Bibliotecas para calcular métricas de RAG já existem. A lacuna é
saber **quais métricas usar, o que é uma nota de aprovação, como construir um dataset que valha
a pena medir e quanto confiar num modelo de linguagem que avalia o trabalho da própria
família.** É disso que este repositório trata.

**English:** [README.md](./README.md)

---

## O que já existe

| Área | Status | Link |
| --- | --- | --- |
| Contexto e escopo | Pronto | [docs/context.md](./docs/context.md) |
| Referência de métricas | Pronto | [docs/metrics.md](./docs/metrics.md) |
| Guia do golden dataset | Pronto | [docs/golden-dataset.md](./docs/golden-dataset.md) |
| Pipeline de avaliação | Pronto | [docs/diagrams](./docs/diagrams) |
| Registros de Decisão de Arquitetura | 5 publicados | [docs/adr](./docs/adr) |
| Contratos (schema do dataset, interface system-response, formato de resultado, prompts de juiz, exemplo completo) | Pronto — Fase 2 | [contracts/schemas](./contracts/schemas) |
| Implementação do toolkit (runner, métricas, juiz, console, gate de CI) | Pronta — Fase 3 | `make up` (veja o README em inglês) |

## As quatro perguntas que isto responde

| Pergunta | Onde |
| --- | --- |
| Quais métricas, e o que é uma nota de aprovação? | [metrics.md](./docs/metrics.md), [ADR-0002](./docs/adr/0002-metric-set.md) |
| Como construir um dataset sem passar três meses rotulando? | [golden-dataset.md](./docs/golden-dataset.md), [ADR-0004](./docs/adr/0004-dataset-construction.md) |
| Dá para confiar num LLM avaliando a saída? | [ADR-0003](./docs/adr/0003-llm-as-judge.md) |
| Como impedir que uma mudança ruim chegue à produção? | [ROADMAP.md](./ROADMAP.md), Milestone 3 |

> Os documentos técnicos são mantidos em inglês para alcançar o público mais amplo possível.
> Este README traz o contexto em português.

## A ideia que vale levar daqui

**Separe falhas de recuperação de falhas de geração.** Uma única nota ponta a ponta diz que o
sistema está em 72% e mais nada. Separar o pipeline diz se o trecho certo nunca foi recuperado
— problema de chunking ou de busca — ou se ele foi recuperado e o modelo o ignorou — problema
de prompt ou de modelo. As correções são completamente diferentes, e uma nota agregada esconde
qual das duas você tem.

Toda métrica em [metrics.md](./docs/metrics.md) está classificada por qual metade do pipeline
ela diagnostica.

## Roadmap

Quatro fases, acompanhadas como milestones no GitHub. Detalhes em [ROADMAP.md](./ROADMAP.md).

1. **Metodologia** — métricas, limiares, dataset, calibração do juiz — pronto
2. **Contratos** — schema do dataset, formato de resultado, especificação do relatório — pronto
3. **Toolkit** — runner, implementação das métricas, relatório HTML, integração com CI — pronto
4. **Validação** — estudo de concordância com humanos, baselines publicados, monitoramento de drift

## Relacionados

- [rag-reference-architecture](https://github.com/prodrigues2023/rag-reference-architecture) — o sistema que este toolkit foi feito para avaliar
- [ai-solution-architecture-kit](https://github.com/prodrigues2023/ai-solution-architecture-kit) — artefatos de governança, incluindo onde a evidência de avaliação é exigida
- [event-driven-dotnet-reference](https://github.com/prodrigues2023/event-driven-dotnet-reference) — mensageria confiável entre serviços

## Autor

Paulo Roberto Franco Rodrigues — AI Solutions Architect.
Vinte anos em sistemas distribuídos; recentemente projetando plataformas de IA cloud-native em
AWS e Azure, incluindo sistemas RAG em produção em um banco e em uma seguradora.
[LinkedIn](https://linkedin.com/in/paulo-roberto-franco-rodrigues)

## Licença

MIT — veja [LICENSE](./LICENSE).
