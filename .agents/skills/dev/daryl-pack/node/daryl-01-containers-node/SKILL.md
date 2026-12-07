---
name: daryl-01-containers-node
description: Dockerfiles multi-stage seguros para Node.js 20+ LTS / Next.js / BullMQ (non-root USER node, standalone build, .dockerignore estrito, healthchecks e graceful shutdown SIGTERM) para web/node.yaml (@daryl).
---

# Sub-Skill Node: Containers & Runtime (`daryl-01-containers-node`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/node.yaml` (Node.js 20+ LTS, Next.js App Router, Prisma, BullMQ).
- **Herda:** `ADR-003` (Zero secrets na imagem), `ADR-004` (Workers isolados), `PAT-008` (Multi-stage non-root).
- **Regra de Pureza:** Aplicar exclusivamente a territórios com `stack_ref: web/node.yaml` (seja projeto monostack ou camada `frontend`/`backend` em projeto multi-stack).

## 2. Padrão Canônico de Execução
1. **Dockerfile Multi-Stage Imutável (`deps` → `builder` → `runner`):**
   - Pinar imagem base explícita (ex.: `node:20.18-bookworm-slim` ou `node:20.18-alpine`, **proibido** `node:latest`).
   - Stage `deps`: `npm ci` determinístico com `package-lock.json`.
   - Stage `builder`: gera `npx prisma generate` e `npm run build` (em Next.js, habilitar `output: "standalone"` para reduzir imagem final em ~80%).
   - Stage `runner`: `ENV NODE_ENV=production`, copia apenas artefatos compilados (`standalone`, `static`, `public`, Prisma client gerado), **sem `devDependencies` e sem código-fonte desnecessário**.
2. **Execução `non-root` & Superfície Mínima:**
   - Definir explicitamente `USER node` (UID `1000` não-privilegiado) antes do `CMD`.
   - `.dockerignore` obrigatório excluindo `node_modules`, `.next`, `.git`, `.env*`, `coverage`, `tests`, `docs`.
   - **Zero segredos de runtime em `ARG`/`ENV` de build:** apenas variáveis públicas de build (`NEXT_PUBLIC_APP_URL`), nunca chaves secretas.
3. **Separação API vs. Worker BullMQ & *Graceful Shutdown*:**
   - Usar a mesma imagem base imutável com `CMD` distinto no `docker-compose.yml` / orquestrador (`node server.js` para web vs. `node dist/worker.js` para BullMQ), nunca executando `npm start` (que não repassa `SIGTERM` corretamente; invocar `node` direto ou via `tini`/`dumb-init`).
   - Configurar `stop_grace_period: 30s` para drenar conexões HTTP e `await worker.close()` antes de finalizar.

## 3. Anti-Patterns (NUNCA)
- Rodar container como `root` ou usar `npm install` (não-determinístico) no lugar de `npm ci`.
- Copiar `.env` para dentro da imagem (`COPY . .` sem `.dockerignore`).
- Usar `CMD ["npm", "run", "start"]` engolindo sinais `SIGTERM` e matando jobs BullMQ no meio.

## 4. Gate Determinístico (`@judith`)
- [ ] `hadolint Dockerfile` sem erros; `docker inspect` confirma `User: "node"` (não-root) e `HEALTHCHECK` configurado.
- [ ] Build multi-stage conclui sem secrets nos layers (`docker history`) e com `NODE_ENV=production`.
- [ ] `.dockerignore` bloqueia `.env*`, `.git` e `node_modules`.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Containerizar app Next.js + BullMQ worker em Node 20.
- **Saída:** `Dockerfile` multi-stage (`node:20.18-alpine`), `output: "standalone"`, `USER node`, `HEALTHCHECK CMD wget -qO- http://127.0.0.1:3000/health || exit 1` e `CMD ["node", "server.js"]` + serviço `worker` separado rodando `["node", "dist/worker.js"]`.

