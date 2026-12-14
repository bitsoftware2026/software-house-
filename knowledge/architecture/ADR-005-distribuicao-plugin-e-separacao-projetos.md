# ADR-005 — Distribuição como Plugin Antigravity e Separação de `projects/`

- **Status:** Aceito (Fase 1 concluída; Fases 2–3 planejadas)
- **Autores:** `@rick` (Chief Architect) & `@judith` (Quality Guardian)
- **Data:** 2026-12-13
- **Complementa:** `ADR-002`, `ADR-003`, `ADR-004`, `knowledge/MASTER_CONTRACT.md`

---

## 1. Contexto

Hoje o repositório `sf` atua como monorepo híbrido contendo duas responsabilidades distintas:

1. **Plataforma de Governança (Software House):** `.agents/` (12 agentes nativos, skills modulares, regras, `hooks.json`, `mcp_config.json`), `control-plane/` (validadores `c1/v1/f1/f2/v2`, hooks, scripts de build e suíte de testes), `knowledge/` (ADRs, arquétipos, verticais, templates ACID) e `evals/software-house/`.
2. **Projetos de Produto e Smoke Tests (`projects/`):** `projects/leadpro/` e `projects/landpages/` (15 verticais, inclusive contendo um repositório `.git` aninhado em `projects/landpages/.git`).

Manter governança e produtos de clientes no mesmo repositório dificulta controle de acesso (RBAC por cliente), ciclos de release independentes e instalação limpa da Software House em novos projetos via Antigravity CLI (`agy`).

---

## 2. Decisão

1. **Empacotamento Nativo SemVer (`plugins/sf-house/`):**
   - A raiz `./` mantém `./GEMINI.md`, `./.mcp.json` e `./.agents/` intactos para o workspace local, sem `.antigravity-plugin/plugin.json` na raiz (evitando conflito com arquivos multi-tool).
   - O script determinístico e idempotente `control-plane/scripts/build_plugin.py` (com suporte a `--check` no CI) gera o pacote autocontido versionado em `plugins/sf-house/` contendo `plugin.json` (aderente estritamente a `https://antigravity.google/schemas/v1/plugin.json`, `additionalProperties: false`, `name: "sf-house"`, SemVer `1.0.0`, `logo: "assets/logo.svg"`), `assets/logo.svg`, `agents/` (12 agentes), `rules/` (`GEMINI.md` + `software-house-rules.md`), `skills/` (skills de 1º nível sem `SKILL.md` aninhados), `mcp_config.json`, `hooks.json` (caminhos relativos `./scripts/hooks/...` sem `../` nem `${PLUGIN_ROOT}`) e `scripts/` (`0755`), validado via `agy plugin validate --strict --json ./plugins/sf-house` com 0 erros e 0 warnings.
2. **Separação Futura de `projects/` em Repositórios Independentes:**
   - `projects/leadpro/` e `projects/landpages/` (ou cada vertical/cliente relevante) serão extraídos para repositórios Git próprios.
   - Cada repositório de produto instalará a governança da Software House como plugin pinado por versão SemVer (ex.: tag `v1.0.0` / release artifact gerado por `build_plugin.py`), desacoplando evoluções da fábrica das entregas de clientes.

---

## 3. Plano de Migração em 3 Fases

| Fase | Escopo | Critério de Saída |
|---|---|---|
| **Fase 1 (Atual)** | Consolidar o pacote nativo autocontido `plugins/sf-house/` via `build_plugin.py --check`, paridade 100% de evals (15 verticais) e CI de 2 estágios (`.github/workflows/software-house-ci.yml`). | `pytest control-plane/`, `run_preprod_gates.py`, `build_plugin.py --check` e `agy plugin validate --strict --json ./plugins/sf-house` verdes (0 warnings). |
| **Fase 2 (Extração)** | Extrair `projects/leadpro/` e `projects/landpages/` (normalizando o `.git` aninhado em `projects/landpages/.git`) para repositórios dedicados via `git subtree split` ou novo repositório com histórico limpo. Publicar tag `v1.0.0` deste repositório. | Projetos rodando CI próprio com plugin `sf-house@v1.0.0` instalado e hooks/validadores ativos. |
| **Fase 3 (Desacoplamento)** | Remover `projects/` deste repositório (mantendo apenas fixtures sintéticas mínimas para testes do `control-plane/`) e automatizar release SemVer do bundle `sf-house` via GitHub Releases. | Repositório `sf` 100% dedicado à governança, evals e distribuição do plugin. |

---

## 4. Relatório de Divergências de Grafia (Nenhuma Pasta Renomeada)

Durante a auditoria de paridade entre `projects/landpages/`, `evals/landpages/` e `knowledge/architecture/verticals/`, foram identificadas as seguintes divergências que **devem ser decididas antes da Fase 2** (mantidas intactas hoje para evitar quebra de referências):

| Pasta Atual | Referência / Grafia Alternativa | Observação |
|---|---|---|
| `projects/landpages/healttech` & `evals/landpages/healttech` | `healthtech` / `VERT-saude.md` | Falta o segundo `h` na grafia em inglês; o vertical canônico em `knowledge/` é `VERT-saude.md`. |
| `projects/landpages/beauttech` & `evals/landpages/beauttech` | `beautytech` | Grafia abreviada sem `y`; não possui `VERT-beauttech.md` próprio (usa `VERT-retailtech + VERT-saude`). |
| `projects/landpages/financas` & `evals/landpages/financas` | `fintech` / `VERT-fintech.md` | Coexiste com `fintech`; contém subpasta `Protocolo-gordo` com `P` maiúsculo (divergindo do padrão kebab-case minúsculo). |
| `projects/landpages/accountech` & `evals/landpages/accountech` | `accountingtech` | Consistente com `VERT-accountech.md` (apenas nota informativa). |

---

## 5. Consequências

- **Positivas:** Versionamento reproduzível de regras/agentes/hooks por SemVer; isolamento de permissões e secrets por cliente; CI mais rápido e focado.
- **Atenções:** Ao consumir `sf-house` como plugin externo em outro repositório, os scripts em `scripts/hooks/` dentro do bundle devem resolver o workspace do cliente (via `Path.cwd()`) quando não houver `control-plane/` local, preservando degradação controlada.
