# ADR 0010 — Produto no artigo por referência, nunca pelo link

- **Data:** 30/12/2026
- **Situação:** aceita
- **Requisitos:** RF-029, RF-030; RN-015, RN-016, RN-017

## Contexto

Um link de afiliado muda: o marketplace troca o parâmetro, a campanha acaba, o
produto sai de linha. Se o link estivesse colado dentro do texto, cada troca viraria
uma caçada por artigos antigos — e um produto fora do ar deixaria link quebrado no
meio da leitura.

## Decisão

O editor escreve `[[produto:referencia]]` no corpo do artigo. Na exibição, a marcação
é trocada pelo card montado a partir do cadastro. O artigo nunca guarda o link.

- Trocar o link de afiliado no cadastro atualiza todos os artigos de uma vez (RN-015).
- Produto inativo, ou de marketplace inativo, faz a marcação sumir inteira: sem card,
  sem espaço vazio e sem link quebrado (RN-016).
- Quando a marcação está sozinha em um parágrafo, o card substitui o parágrafo
  inteiro, para não aninhar um bloco dentro de `<p>`.
- Produtos que devem aparecer depois do texto são escolhidos em um campo do
  formulário do artigo, e viram `ArticleProduct` com `placement=AT_END`.

`ArticleProduct` é sincronizado a cada gravação do artigo, a partir do texto e desse
campo, para que o relatório saiba onde cada produto aparece.

O aviso de link comercial entra antes do primeiro card do artigo e dentro de cada um
(RF-030); o aviso do marketplace, quando existe, substitui o padrão. Todo link de
produto sai com `rel="sponsored nofollow noopener"` (RN-017).

## Consequências

- Uma referência inexistente simplesmente não vira card: o texto continua inteiro.
- Renomear a referência de um produto quebra as marcações antigas. Por isso a tela do
  produto mostra a referência pronta para copiar, e a referência não muda sozinha ao
  editar o nome.
- Trocar a marcação por um editor visual, se um dia houver, não muda nada do lado do
  armazenamento: o que está gravado continua sendo a referência.
