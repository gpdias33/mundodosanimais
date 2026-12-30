# ADR 0011 — Clique registrado em paralelo, com redirecionamento como exceção

- **Data:** 30/12/2026
- **Situação:** aceita
- **Requisitos:** RF-031, RF-032; RN-018, RN-020, RN-024, RN-026, RN-027

## Contexto

Vários programas de afiliados proíbem mascarar o link: o leitor precisa ver e seguir
o endereço do marketplace. Ao mesmo tempo, o painel precisa saber quais produtos e
artigos geram clique — sem identificar quem clicou e sem atrapalhar a navegação.

## Decisão

O modo padrão é o **link direto**: o botão aponta para o link de afiliado, e a página
avisa o servidor em paralelo, por um POST curto com `keepalive`. Se o aviso falhar,
não acontece nada do lado do leitor — ele já está no marketplace.

O **redirecionamento interno** (`/ir/<referencia>/`) só é usado quando o marketplace
está cadastrado nesse modo. Lá também uma falha no registro não segura ninguém: o
`HttpResponseRedirect` sai de qualquer jeito.

A privacidade segue a mesma receita das visualizações (ADR 0007): o IP entra apenas
no cálculo de um código temporário, com chave trocada diariamente, guardado no cache
por 10 segundos para absorver cliques repetidos (RN-024). `ProductClick` guarda
produto, artigo e instante — nada mais.

Diferente das visualizações, o clique é gravado linha a linha, porque o relatório
precisa filtrar por período e exportar CSV (RF-032). O prazo de 13 meses do RN-027 é
aplicado pelo comando `purge_data`.

## Consequências

- Navegador sem `fetch`, ou com o script bloqueado, não registra o clique no modo
  direto. O leitor chega ao marketplace do mesmo jeito; a contagem é subestimada, não
  superestimada.
- O endpoint de aviso exige o token CSRF da página, então um formulário oculto no
  artigo fornece o token sem exigir sessão do leitor.
- Robôs conhecidos e usuários internos não contam, como nas visualizações.
- Toda tela de clique repete que clique não é venda nem comissão (RN-020): vendas são
  conferidas na conta de cada marketplace.
