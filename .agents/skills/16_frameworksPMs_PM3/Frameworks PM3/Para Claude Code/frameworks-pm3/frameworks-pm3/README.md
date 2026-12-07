
██████╗  ███╗   ███╗ ██████╗
██╔══██╗ ████╗ ████║ ╚════██╗
██████╔╝ ██╔████╔██║  █████╔╝
██╔═══╝  ██║╚██╔╝██║  ╚═══██╗
██║      ██║ ╚═╝ ██║ ██████╔╝
╚═╝      ╚═╝     ╚═╝ ╚═════╝

Frameworks para PMs · Escola de Product Management

# Frameworks para PMs — PM3

Um conjunto de **16 skills** para o Claude que transformam os principais frameworks de
produto em mentorias guiadas: cada skill conduz você por um framework, uma etapa de cada
vez, e entrega um **artefato pronto** para levar ao time, uma tabela priorizada, uma
árvore de métricas, um canvas, uma user story, um documento de avaliação.

Não é teoria: as skills fazem o trabalho **com você**, no contexto real do seu produto.

---

## Instalação

As skills rodam no **Claude Code**. Para instalar:

**1. Baixe e descompacte** o pacote `frameworks-pm3.zip`.

**2. Copie as pastas das skills** para a sua pasta de skills do Claude:

- **Mac / Linux:** `~/.claude/skills/`
- **Windows:** `%USERPROFILE%\.claude\skills\`

Se a pasta `skills` ainda não existir, crie-a. Ao final você deve ter algo assim:

```
~/.claude/skills/
├── pm3-rice-score/
│   └── SKILL.md
├── pm3-arvore-de-metricas/
│   └── SKILL.md
├── pm3-matriz-csd/
│   └── SKILL.md
└── ... (as 16 skills)
```

**3. Abra uma nova sessão** do Claude Code. As skills são detectadas automaticamente —
não precisa configurar nada.

**4. Pronto.** Descreva sua situação em linguagem natural que a skill certa entra em ação.

---

## Como usar

Você não precisa decorar nomes de framework. Há duas formas de começar:

**1. Já sabe o que precisa?** É só falar — a skill certa entra em ação sozinha:

| Você diz… | A skill que responde |
|---|---|
| "preciso priorizar meu backlog" | RICE Score |
| "não sei por onde começar nesse projeto novo" | Matriz CSD |
| "qual métrica minha squad deveria acompanhar?" | North Star Metric |
| "vale a pena essa oportunidade?" | Opportunity Assessment |
| "como calculo o CAC?" | Métricas de Produto |
| "o que entra na primeira versão?" | User Story Mapping |

**2. Não sabe por onde começar?** Comece pelo **Product Flow** — é a porta de entrada do
conjunto. Ele pergunta em que etapa do produto você está (definir o problema, explorar,
entregar, medir) e te leva à ferramenta certa daquele momento. Diga algo como
*"não sei qual o próximo passo"* que ele assume a condução.

---

## As 16 skills

### Estratégia & negócio
| Skill | Quando usar |
|---|---|
| Product Strategy (DHM) | Definir a estratégia de produto e criar vantagem difícil de copiar |
| Model Canvas | Mapear como o negócio gera valor e ganha dinheiro (Business/Lean Canvas) |
| TAM · SAM · SOM | Dimensionar o tamanho de mercado e o potencial de receita |
| Contabilidade & Finanças | Ler um DRE e avaliar o retorno financeiro de uma iniciativa (VPL, TIR) |

### Discovery & problema
| Skill | Quando usar |
|---|---|
| Matriz CSD | Organizar o começo caótico de um projeto (certezas, suposições, dúvidas) |
| Opportunity Assessment | Decidir se uma oportunidade específica vale ser explorada |
| Continuous Discovery | Tornar o discovery um hábito semanal (Dual-Track) |

### Priorização
| Skill | Quando usar |
|---|---|
| RICE Score | Priorizar iniciativas já listadas por Reach, Impact, Confidence, Effort |

### Entrega
| Skill | Quando usar |
|---|---|
| User Story Mapping | Organizar o backlog por jornada e definir o que entra em cada release |
| Boas Histórias (INVEST) | Escrever/refinar uma user story com critérios de aceite |

### Métricas & resultado
| Skill | Quando usar |
|---|---|
| North Star Metric | Escolher a métrica-guia do produto/squad |
| Árvore de Métricas | Desdobrar a North Star nas métricas do dia a dia |
| Métricas de Produto | Calcular e interpretar CAC, LTV, NPS, churn… |

### Base & apoio
| Skill | Quando usar |
|---|---|
| Product Flow | Porta de entrada — indica a ferramenta certa de cada etapa do processo |
| Princípios de Produto | Definir os valores que guiam as decisões do time |
| Glossário de Produto | Entender termos e siglas do dia a dia |

---

## Requisitos

- **Claude Code** instalado (CLI, app desktop ou extensão de IDE).
- Nenhuma configuração extra, chave de API ou dependência — as skills são apenas texto.

---

_Framework compartilhado pela PM3 — Escola de Product Management._
