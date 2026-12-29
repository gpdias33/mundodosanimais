# ADR 0003 — Perfis como grupos do Django

- **Data:** 29/12/2026
- **Situação:** aceita
- **Requisitos:** RF-039, RF-043; seção 3 do PRD

## Contexto

O MVP tem três perfis internos: Redator, Editor e Administrador. A V2 e a V3 trazem
outros (responsável comercial, moderador). Um campo `role` no usuário seria mais
simples de ler, mas não aproveita as permissões por modelo do Django nem o
`{{ perms }}` dos templates.

## Decisão

Cada perfil é um `Group` do Django, criado e atualizado pelo comando idempotente
`python manage.py create_groups`. O `User` expõe `is_writer`, `is_editor` e
`is_administrator`, que leem os grupos e tratam o superusuário como tendo todos.

A hierarquia é cumulativa: o administrador acessa o que o editor acessa, e o editor,
o que o redator acessa.

## Consequências

- O menu do painel e as views consultam `request.user.is_editor` e
  `is_administrator`; as permissões por modelo continuam valendo nas telas de
  cadastro.
- Como os apps de conteúdo entram da E1 em diante, o comando lista as permissões
  ainda inexistentes como pendentes e deve ser executado de novo a cada etapa.
- O grupo `Administrador` recebe todas as permissões dos apps do projeto, inclusive
  as dos apps criados depois, sem precisar editar listas.
- Trocar o perfil de alguém é mudar o grupo no Django Admin, sem migração.
- Cada view verifica a permissão no servidor: o menu esconde, mas não protege
  (US-011, RNF-007).
