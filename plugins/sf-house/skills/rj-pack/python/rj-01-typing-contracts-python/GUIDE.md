---
name: rj-01-typing-contracts-python
description: Tipagem estrita Python 3.12+ (type hints, Annotated, Protocol), Pydantic v2 (extra='forbid'), pydantic-settings fail-fast, FastAPI dependencies e Ruff + Mypy strict para web/python.yaml (@rj).
---

# Sub-Skill Python: Typing & Contracts (`rj-01-typing-contracts-python`)

## 1. Vínculo com `knowledge/` & Stack
- **Stack Obrigatória:** `.agents/stack/web/python.yaml` (Python 3.12+ Strict Type Hints, FastAPI, Pydantic v2 `ConfigDict(extra="forbid")`, Ruff, Mypy).
- **Herda:** `ADR-003` (Validação estrita OWASP), `PAT-003`, `PAT-008` (fail-fast env).
- **Regra de Pureza:** Usar exclusivamente em projetos cujo `stack_ref` backend é `web/python.yaml`. **Nunca** misturar com `rj-01-typing-contracts-node`.

## 2. Padrão Canônico de Execução
1. **Tipagem Estrita Python 3.12+ (`mypy --strict`):**
   - Anotar 100% de parâmetros, retornos e atributos usando sintaxe moderna (`list[str]`, `str | None`, `NewType("TenantId", UUID)`, `Protocol`, `TypedDict`, `Annotated[...]`).
   - Proibido `Any` sem justificativa documentada ou `# type: ignore` genérico para mascarar erro de contrato.
2. **Validação de Borda com Pydantic v2 (`extra="forbid"`):**
   - Criar `BaseSchema(BaseModel)` com `model_config = ConfigDict(extra="forbid", strict=False, frozen=True)` para inputs de API e DTOs de worker, rejeitando campos desconhecidos com `422` (anti-Mass Assignment).
   - Usar `Annotated[int, Field(ge=0)]` (centavos) ou `Decimal` com validação de casas decimais para valores monetários — **proibido `float`** em dinheiro (`CAP-04`).
3. **Configuração *Fail-Fast* no Startup (`pydantic-settings`):**
   - Centralizar configurações em `Settings(BaseSettings)` validado na inicialização da aplicação e espelhado 100% em `.env.example`; se faltar `DATABASE_URL`, `REDIS_URL` ou `JWT_SECRET`, falhar imediatamente antes de abrir a porta ASGI.
4. **Anotações FastAPI & Geração OpenAPI 3.0:**
   - Usar `Annotated[AuthContext, Depends(get_auth_context)]`, `response_model=...`, `status_code=...` e `responses={401: ..., 409: ..., 422: ...}` para que `/openapi.json` reflita 100% o `docs/SDD.md` (alimentando o client tipado da `@carol` em projetos multi-stack).

## 3. Anti-Patterns (NUNCA)
- Receber `dict[str, Any]` ou `Request.json()` cru em rotas `POST/PUT/PATCH` sem modelo Pydantic `extra="forbid"`.
- Usar `os.getenv("SECRET")` espalhado com valor default inseguro em produção.
- Usar `float` em modelos financeiros ou esquecer `async def` / `httpx.AsyncClient` bloqueando o event loop do Uvicorn.

## 4. Gate Determinístico (`@judith`)
- [ ] `ruff check .` e `mypy src/ backend/` passam com 0 erros.
- [ ] 100% dos schemas de entrada herdam `ConfigDict(extra="forbid")` (teste confirma `422` ao enviar campo extra).
- [ ] `Settings()` falha imediatamente no boot caso variável obrigatória de `.env.example` esteja ausente.

## 5. `[EXEMPLO]` Few-Shot
- **Entrada (`SDD.md`):** Payload `CreateChargeRequest` com `amount_cents` e moeda `BRL`.
- **Saída:** `class CreateChargeRequest(BaseModel): model_config = ConfigDict(extra="forbid"); amount_cents: Annotated[int, Field(gt=0)]; currency: Literal["BRL"]; description: Annotated[str, Field(min_length=3, max_length=140)]`.

