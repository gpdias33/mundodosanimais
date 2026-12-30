# ADR 0006 — Imagens regravadas em WebP no momento do envio

- **Data:** 29/12/2026
- **Situação:** aceita
- **Requisitos:** RF-021, RNF-004, RNF-009

## Contexto

O blog é feito de fotografias, e o desempenho (RNF-001) depende do peso das imagens.
Arquivos enviados por pessoas trazem EXIF — inclusive localização —, extensão que não
corresponde ao conteúdo e dimensões muito maiores do que a página usa.

## Decisão

No envio, `MediaImage` confere o arquivo pelo conteúdo (Pillow, não pela extensão),
recusa o que não for JPEG, PNG ou WebP ou passar de 5 MB, e então regrava a imagem:

- em WebP, com nome gerado pelo sistema (UUID), sem reaproveitar o nome original;
- sem metadados, porque os pixels são copiados para uma imagem nova;
- reduzida a 1600 px de largura, com versões de 320, 640 e 1024 px guardadas em
  `variants` e servidas por `srcset`.

As versões são geradas uma vez, no envio, e não a cada exibição.

## Consequências

- O envio é mais lento (três a quatro gravações), o que é aceitável para uma
  operação manual e pouco frequente.
- A imagem original não é mantida: um recorte diferente exige enviar de novo.
- `delete()` apaga também as versões. No Windows, o arquivo precisa estar fechado
  antes de ser removido — por isso as chamadas explícitas a `close()`.
- Imagem em uso é protegida: o campo `cover` usa `PROTECT`, e a tela diz em quantos
  registros ela aparece.
- Animações em GIF ou WebP animado não são suportadas; só o primeiro quadro
  sobreviveria.
