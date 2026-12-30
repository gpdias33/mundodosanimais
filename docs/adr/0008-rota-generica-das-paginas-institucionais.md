# ADR 0008 — Rota genérica das páginas institucionais por último

- **Data:** 29/12/2026
- **Situação:** aceita
- **Requisitos:** RF-008; seção 9 do PRD

## Contexto

O PRD define os endereços institucionais na raiz: `/sobre/`, `/contato/`,
`/privacidade/`, `/cookies/`, `/termos/` e `/anuncie/`. Eles são editáveis no painel,
então a lista não pode estar no código.

## Decisão

Uma única rota `'<slug:slug>/'` atende todas as páginas institucionais, e ela é a
**última** de `app/urls.py`, depois de todas as rotas fixas (`painel/`, `artigos/`,
`categorias/`, `tags/`, `autores/`, `busca/`, `contato/`, `django-admin/`). Assim uma
página chamada "busca" nunca cobre a busca do blog — há teste para isso.

`/contato/` tem view própria, porque é formulário. `Page.get_absolute_url()` devolve a
rota do formulário quando o slug é `contato`, de modo que o rodapé aponta para o lugar
certo sem caso especial no template.

Um botão no painel cria de uma vez as seis páginas previstas, como rascunho, para que
ninguém precise lembrar os slugs.

## Consequências

- Endereço inexistente responde 404 pela rota genérica, com a página 404 do blog, que
  oferece busca e categorias (RF-010).
- Páginas novas não exigem mexer no código nem reiniciar o servidor.
- Um slug de página igual ao de uma rota fixa é ignorado em silêncio: a rota fixa
  vence. O painel não impede o cadastro; o teste garante o comportamento.
- Quando a E3 trouxer `Redirect` (RF-038), ele entra antes desta rota, para que um
  endereço antigo redirecione em vez de cair no 404.
