# ADR 0002 — Usuário próprio, identificado pelo e-mail

- **Data:** 29/12/2026
- **Situação:** aceita
- **Requisitos:** RF-012, RF-043

## Contexto

Trocar o modelo de usuário depois da primeira migração é trabalhoso no Django. O
blog tem poucas contas, todas internas, e o e-mail já é o dado que as identifica —
inclusive para recuperar a senha.

## Decisão

O app `authentication` define `User` (`AbstractBaseUser` + `PermissionsMixin`) já na
primeira migração, com `email` único como `USERNAME_FIELD` e `name` obrigatório. Não
há nome de usuário.

## Consequências

- A entrada no painel é pelo e-mail (`/painel/entrar/`).
- `createsuperuser` pede e-mail, nome e senha.
- Desativar uma conta (`is_active=False`) encerra o acesso e mantém os artigos
  (US-011).
- Para administrar o sistema, a conta precisa do grupo `Administrador` e de
  `is_staff`, que é o que o Django Admin exige (RF-043).
- Qualquer app futuro aponta para `settings.AUTH_USER_MODEL`, nunca para o `User`
  do Django.
