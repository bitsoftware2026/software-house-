# PAT-001: Pattern de Sanitização e CI/CD Seguro sem Vazamento de Credenciais

## Objetivo
Garantir que projetos do squad mantenham a base de código sanitizada, eliminando código morto/legado e prevenindo qualquer vazamento de chaves ou segredos em repositórios públicos ou pipelines CI/CD.

## Diretrizes de Sanitização
1. **Controle Estrito de `.gitignore`**:
   - `node_modules`, `dist`, `.env*`, `.vercel`, `scratch/`, `*.pem` e `*.log` NUNCA entram no repositório.
   - Sempre executar `git rm --cached .env` caso o arquivo `.env` tenha sido commitado inadvertidamente.

2. **GitHub Actions / Pipeline CI/CD**:
   - Nunca hardcodar secrets ou tokens nos arquivos `.yml`.
   - Utilizar a sintaxe `${{ secrets.SECRETS_NAME }}` para injeção em runtime.
   - Não silenciar falhas de testes no CI (remover `|| echo "ok"`).

3. **Remoção de Código Morto (Dead Code Pruning)**:
   - Modais, endpoints e slices legados que não fazem parte do fluxo ativo (ex: pré-inscrição em atividades) devem ser redirecionados para as abstrações oficiais (`PASSAPORTE` e `Vitrine Pública`).
