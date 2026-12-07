```
██████╗  ███╗   ███╗ ██████╗
██╔══██╗ ████╗ ████║ ╚════██╗
██████╔╝ ██╔████╔██║  █████╔╝
██╔═══╝  ██║╚██╔╝██║  ╚═══██╗
██║      ██║ ╚═╝ ██║ ██████╔╝
╚═╝      ╚═╝     ╚═╝ ╚═════╝
```

# Frameworks para PMs — PM3

16 skills que transformam os principais frameworks de produto em mentorias guiadas. Cada
skill conduz você por um framework, uma etapa de cada vez, e entrega um artefato pronto pra
levar ao time.

Nunca mexeu com skills? Sem problema. Uma "skill" é só um arquivo de instruções que ensina o
Claude a te guiar. Você **instala uma vez** e ela fica disponível nas suas conversas.

---

## Qual caminho é o seu?

- **Uso o Claude no site (claude.ai) ou no app de computador** → **Caminho A** (o mais comum).
- **Uso o Claude Code (terminal / IDE)** → **Caminho B**.

Na dúvida: se você conversa com o Claude numa janela de chat, é o **Caminho A**.

---

## Caminho A — Claude no site ou no app

Aqui você instala **uma skill de cada vez**. Os arquivos estão na pasta
**`Para o chat (site e app)`** (são 16 arquivos `.zip`, um por skill).

1. Abra o Claude e vá em **Settings** (Configurações).
2. No menu, procure **Capabilities** (Capacidades) ou **Skills**.
3. Clique em **Add** (Adicionar) → **Upload skill**.
4. **Arraste UM** dos arquivos `.zip` (comece pelo `pm3-rice-score.zip`).
5. A skill aparece na lista. Repita os passos 3-4 para cada uma que quiser.

**Não precisa instalar as 16 de uma vez.** Sugestão pra começar:
`pm3-rice-score`, `pm3-matriz-csd`, `pm3-north-star-metric`, `pm3-product-flow`.

> Deu erro **"Zip must contain exactly one SKILL.md file"**? Você arrastou o arquivo
> errado. Use os `.zip` desta pasta — cada um tem só uma skill.

**Funcionou?** Volte para uma conversa e escreva algo como *"preciso priorizar meu backlog"*.
O Claude vai usar a skill e te conduzir.

---

## Caminho B — Claude Code (terminal / IDE)

1. Na pasta **`Para Claude Code`**, descompacte o `frameworks-pm3.zip`.
2. Copie as 16 pastas para a sua pasta de skills:
   - **Mac / Linux:** `~/.claude/skills/`
   - **Windows:** `%USERPROFILE%\.claude\skills\`
3. Abra uma **nova sessão** do Claude Code — as skills são detectadas sozinhas.
4. Pronto. Descreva sua situação que a skill certa entra em ação.

---

## Como usar (depois de instalar)

Você não decora nome de framework. É só falar o que precisa:

| Você diz… | Skill que responde |
|---|---|
| "preciso priorizar meu backlog" | RICE Score |
| "não sei por onde começar nesse projeto" | Matriz CSD |
| "qual métrica minha squad deveria acompanhar?" | North Star Metric |
| "vale a pena essa oportunidade?" | Opportunity Assessment |
| "como calculo o CAC?" | Métricas de Produto |
| "não sei qual o próximo passo" | Product Flow |

Na dúvida sobre qual usar, comece pelo **Product Flow** — ele te aponta a ferramenta certa
de cada momento.

---

_Framework compartilhado pela PM3 — Escola de Product Management._
