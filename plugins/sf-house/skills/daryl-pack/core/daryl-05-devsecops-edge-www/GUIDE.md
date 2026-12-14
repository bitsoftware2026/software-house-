---
name: daryl-05-devsecops-edge-www
description: Segurança de pipeline (Semgrep SAST, Gitleaks, Hadolint, Trivy), Reverse Proxy/Edge agnóstico (Caddy, Nginx, Cloudflare), DNS/TLS 1.3 www, headers OWASP e smoke check pós-deploy com auto-rollback para @daryl.
---

# Sub-Skill Core: DevSecOps, Edge & Deploy `www` (`daryl-05-devsecops-edge-www`)

## 1. Vínculo com `knowledge/` & Stack
- **Herda:** `ADR-003` (TLS 1.3, OWASP, zero secrets), `ADR-004` (Rate Limit & Timeouts), `PAT-003`, `PAT-008`.
- **Aplica-se a:** Pipeline CI/CD e camada de publicação web (`Caddy` / `Nginx` / `Cloudflare` / PaaS).

## 2. Padrão Canônico de Execução
1. ** Portões DevSecOps no CI (`< 5 min` em paralelo):**
   - **Secret Scan (`Gitleaks`):** varre commits e working tree bloqueando chaves vazadas.
   - **SAST (`Semgrep`):** rulesets `p/owasp-top-ten`, `p/security-audit` e ruleset da linguagem (`p/typescript` ou `p/python`), falhando o build em severidade `ERROR`/`HIGH`.
   - **Container & Supply Chain (`Hadolint` + `Trivy`):** valida boas práticas do `Dockerfile` e bloqueia imagens com CVEs `CRITICAL`/`HIGH` corrigíveis sem patch.
2. **Publicação Web Server, Domínio `www` & TLS 1.3:**
   - Configurar DNS e Reverse Proxy (`Caddy` com HTTPS automático Let's Encrypt, `Nginx` ou `Cloudflare` Full Strict) garantindo **redirect canônico `301`** (`apex → https://www.<dominio>` ou vice-versa, sem loops) e redirect `HTTP (80) → HTTPS (443)` com **TLS 1.3**.
   - Limitar tamanho máximo de payload no proxy (`client_max_body_size` / `request_body max_size`), timeouts de upstream e rate limit de borda em `/api/v1/auth/*` e `/api/v1/webhooks/*`.
3. **Headers de Segurança Obrigatórios (OWASP Secure Headers):**
   - Emitir em todas as respostas:
     - `Strict-Transport-Security: max-age=63072000; includeSubDomains; preload`
     - `Content-Security-Policy` restritiva (sem `unsafe-eval` em produção)
     - `X-Content-Type-Options: nosniff`
     - `Referrer-Policy: strict-origin-when-cross-origin`
     - `Permissions-Policy` mínima + ocultação de banner de versão (`Server` / `X-Powered-By`).
4. **Smoke Check Determinístico Pós-Deploy + Auto-Rollback:**
   - Imediatamente após o deploy em produção, executar script automatizado verificando:
     1. `https://www.<dominio>/health` e `/ready` retornando `200 OK` em `< 2s`;
     2. Certificado TLS válido e redirect `http://` → `https://`;
     3. Presença de `Strict-Transport-Security` e `X-Content-Type-Options`.
   - Se qualquer verificação falhar após `3` tentativas curtas, o job dispara **rollback imediato** para o `sha-<anterior>` e alerta crítico (`PAT-007`).

## 3. Anti-Patterns (NUNCA)
- Usar Cloudflare em modo SSL `Flexible` (tráfego em texto claro entre Cloudflare e origem) ou desabilitar verificação TLS.
- Expor container da API diretamente na porta 80/443 sem reverse proxy/WAF e headers de segurança.
- Concluir pipeline de deploy sem validar `/ready` no domínio real pós-subida.

## 4. Gate Determinístico (`@judith`)
- [ ] Jobs `gitleaks`, `semgrep` e `trivy`/`hadolint` ativos no CI sem `continue-on-error` mascarando falhas críticas.
- [ ] Config de Edge/Reverse Proxy (`Caddyfile` / `nginx.conf` / IaC) aplica TLS 1.3, redirect canônico `www`, limite de body e headers OWASP.
- [ ] Step de smoke check pós-deploy automatizado com trigger de rollback em falha.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`TASK-PR`):** Publicar micro-serviço em `https://www.exemplo.com.br` com Caddy + Cloudflare Full (Strict).
- **Saída:** `Caddyfile` redirecionando `exemplo.com.br` (`301`) para `https://www.exemplo.com.br`, aplicando `header` HSTS/CSP/`nosniff` + `reverse_proxy api:3000`, e script pós-deploy validando `curl -fsSI https://www.exemplo.com.br/ready` com fallback automático para a tag SHA anterior.

