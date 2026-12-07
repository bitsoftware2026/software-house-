# PAT-008: Infraestrutura Efêmera, CI/CD & Rollback em Massa (*Golden Pipeline*)

## Objetivo
Padronizar um único pipeline reutilizável de build, qualidade, segurança e deploy para todos os micro-serviços e landing pages da Software House, permitindo entregar em escala com **zero push direto em `main`** e **rollback em menos de 2 minutos**.

---

## 1. Golden Pipeline (Etapas Obrigatórias por PR)

```text
[PR Aberto]
   ├─ 1. Lint & Typecheck (ESLint / TypeScript strict / Ruff / Mypy)
   ├─ 2. Testes Unitários & Integração (Cobertura ≥ 95% — Gate @judith)
   ├─ 3. Segurança Estática (Semgrep SAST + Secret Scan + Audit de Dependências)
   ├─ 4. Build de Produção (Next.js / Docker multi-stage)
   └─ 5. Deploy em Preview Environment efêmero (URL isolada por PR)
```

- **Proteção de Branch:** Merge em `main` bloqueado sem CI 100% verde + aprovação de qualidade (`Score ≥ 9`).
- **Build Seletivo em Monorepo:** Executar testes e deploy apenas dos apps/pacotes afetados pelo diff (`turbo` / path filters).

---

## 2. Estratégia de Deploy, Banco de Dados e Rollback
- **Containers Imutáveis:** Imagens Docker *multi-stage* com usuário não-root, pin de versão da imagem base e tag imutável por SHA do commit (`sha-abc1234`), nunca apenas `:latest`.
- **Migrações Zero-Downtime (*Expand-and-Contract*):**
  1. *Expand:* adicionar nova coluna/tabela compatível com a versão anterior;
  2. *Deploy:* subir código que grava nos dois formatos ou lê com fallback;
  3. *Contract:* remover coluna antiga apenas em release posterior, garantindo que rollback nunca quebre o schema.
- **Rollback em 1 Clique:** Manter sempre as últimas N releases imutáveis prontas para reversão imediata caso o monitoramento (`PAT-007`) detecte regressão pós-deploy.
- **Backups Automatizados:** Snapshot diário criptografado de banco de dados + **teste mensal de restore** em ambiente isolado (backup não testado não é backup).

---

## 3. Gestão de Ambientes e Segredos
- Separação rígida entre `development`, `staging/preview` e `production` (chaves de sandbox em preview; chaves de produção apenas em secrets protegidos de `main`).
- `.env` local jamais versionado; `.env.example` sempre sincronizado com todas as variáveis exigidas pelo app (validado no boot via Zod/Pydantic — *fail fast*).

---

## 4. Checklist Pré-Produção (`@devops` & `@judith`)
- [ ] Workflow `.github/workflows/ci-cd.yml` ativo bloqueando merge em caso de falha de teste, lint ou SAST.
- [ ] Validação *fail-fast* de variáveis de ambiente no startup da aplicação.
- [ ] Estratégia de rollback documentada e testada em `staging`.
- [ ] Backup automático habilitado com política de retenção e alerta de falha.

