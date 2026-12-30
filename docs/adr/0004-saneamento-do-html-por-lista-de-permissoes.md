# ADR 0004 — Saneamento do HTML do editor por lista de permissões

- **Data:** 29/12/2026
- **Situação:** aceita
- **Requisitos:** RF-014, RNF-008; US-005

## Contexto

O corpo do artigo é gravado como HTML e exibido como HTML. Sem filtro, qualquer
`<script>` colado no editor viraria código executado no navegador do leitor. O PRD
ainda exige vídeo incorporado apenas de fontes permitidas.

## Decisão

Todo HTML passa por `app/html.py` antes de ser gravado, com **lista de permissões**
(o que não está na lista cai), usando a biblioteca `nh3` — a ligação Python do
Ammonia, mantido pelo projeto Rust-Ammonia. O saneamento acontece no `clean()` do
modelo e no `clean_body()` do formulário, então nenhum caminho de gravação escapa.

Os `iframe` são conferidos antes: só sobrevivem os de YouTube e Vimeo, por HTTPS. O
`rel` dos links é definido pelo saneador (`noopener noreferrer`), não pelo texto.

Resumos, nomes, legendas e descrições usam `sanitize_text`, que remove toda a
marcação e devolve texto puro.

## Consequências

- `{{ article.body|safe }}` só é aceitável porque o conteúdo já foi saneado na
  gravação. Nenhum outro campo é exibido com `safe`.
- Ampliar o editor (um novo tipo de bloco, outra fonte de vídeo) é editar as listas
  em `app/html.py`, em um lugar só.
- Conteúdo gravado antes de uma restrição nova só é re-saneado quando o artigo é
  salvo de novo.
- Entra uma dependência compilada (`nh3`), com rodas prontas para Windows e Linux.
  A alternativa, escrever o filtro à mão, foi descartada: é exatamente o tipo de
  código em que um detalhe esquecido vira falha de segurança.
