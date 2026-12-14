---
name: carol-03-design-system-a11y
description: Consumo sob demanda de knowledge/style-guide/, tokens de design, 5 estados vitais de UI, acessibilidade WCAG 2.1 AA e conformidade Brand-Neutral para aplicações web (@carol).
---

# Sub-Skill Core: Design System & Acessibilidade (`carol-03-design-system-a11y`)

## 1. Vínculo com `knowledge/` & Stack
- **Herda:** `knowledge/style-guide/*`, `docs/design.md`, `VERT-govtech` (WCAG 2.1 AA / eMAG), `PAT-002`.
- **Aplica-se a:** `web/node.yaml` (Tailwind tokens) e `web/python.yaml` (`.streamlit/config.toml` + tema controlado).

## 2. Padrão Canônico de Execução
1. **Consumo Cirúrgico de `knowledge/style-guide/` (Zero Context Bloat):**
   - Ler **exclusivamente o único arquivo** de `knowledge/style-guide/<referencia>.md` declarado em `docs/design.md` ou `docs/ADR.md` (nunca carregar múltiplos guias simultaneamente).
   - Extrair apenas tokens semânticos (`surface`, `ink`, `accent`, `border`, `danger`, `success`, tipografia, raios e espaçamento) centralizados em arquivo único de tema (`tailwind.config.ts` / `tokens.css` ou `.streamlit/config.toml`).
2. **Os 5 Estados Obrigatórios de Toda Tela/Organismo:**
   - Todo módulo conectado a dados implementa explicitamente os 5 estados vinculados ao BDD (`docs/ACCEPTANCE-CRITERIA.md`):
     1. **`loading`:** skeleton ou indicador acessível (`aria-busy="true"`), sem *layout shift* (CLS baixo);
     2. **`empty`:** estado vazio orientativo com ação clara de criação/onboarding (`PAT-009`);
     3. **`error`:** mensagem amigável sem stack trace/SQL + botão seguro de retry e `correlation_id` copiável;
     4. **`success`:** renderização limpa com hierarquia visual clara;
     5. **`permission_denied`:** bloqueio explícito (`403`) alinhado ao RBAC/entitlements (`PAT-005`), sem vazar controles administrativos ocultos.
3. **Acessibilidade Obrigatória (WCAG 2.1 AA / WAI-ARIA):**
   - Contraste mínimo `4.5:1` (texto normal) e `3:1` (texto grande/componentes), navegação 100% operável por teclado (`Tab`, `Enter`, `Esc`, foco visível), landmarks semânticos (`header`, `nav`, `main`, `aside`), labels explícitos em todos os inputs e mensagens de erro associadas via `aria-describedby` / `role="alert"`.
4. **Diretriz Brand-Neutral:**
   - Zero nomes de marcas comerciais de terceiros ou assets proprietários copiados; microcopys claras e orientadas à tarefa (`docs/COPYWRITING.md`).

## 3. Anti-Patterns (NUNCA)
- Hardcodar cores hexadecimais aleatórias fora dos tokens definidos no tema do projeto.
- Entregar tela que só trata o "caminho feliz" omitindo `loading`, `empty`, `error` ou `permission_denied`.
- Usar `div` clicável sem papel semântico (`button`), sem suporte a teclado ou sem contraste acessível.

## 4. Gate Determinístico (`@judith`)
- [ ] Tema consome tokens centralizados derivados do `style-guide` declarado em `docs/design.md`.
- [ ] Testes de UI cobrem os 5 estados (`loading`, `empty`, `error`, `success`, `permission_denied`).
- [ ] Auditoria automatizada (`axe-core` em Node ou checagem semântica/labels) passa sem violações críticas de acessibilidade.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Tabela multi-tenant de faturas com filtro e ação de reenvio.
- **Saída:** Organismo `InvoicesTable` com skeleton no `loading`, mensagem "Nenhuma fatura encontrada" no `empty`, alerta `role="alert"` + botão "Tentar novamente" com `correlation_id` no `error`, estado `403` sem ações destrutivas e contraste AA validado.

