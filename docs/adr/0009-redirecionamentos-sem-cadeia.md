# ADR 0009 — Redirecionamentos criados sozinhos, sem cadeia

- **Data:** 30/12/2026
- **Situação:** aceita
- **Requisitos:** RF-038; RN-014; US-010

## Contexto

Mudar o endereço de um conteúdo que já está no ar quebra links externos e o que o
Google tem indexado. O PRD pede o 301 automático e proíbe duas coisas: cadeias de
redirecionamento e reaproveitar um endereço antigo em outro conteúdo.

## Decisão

`Redirect` (no app `pages`) guarda os pares endereço antigo → endereço novo. O par é
criado sozinho quando o slug muda em um artigo que já saiu do rascunho ou em uma
página publicada. Rascunho que muda de slug não gera nada: aquele endereço nunca
esteve no ar.

`record_move()` evita cadeias em toda gravação:

1. tudo o que apontava para o endereço antigo passa a apontar para o novo;
2. se o endereço novo era um "antigo" de alguém, aquele registro é apagado — o
   endereço voltou a existir;
3. o par novo é gravado.

O atendimento fica em um middleware que só age sobre respostas 404. Assim o custo é
zero nas páginas que existem, e nenhuma rota precisa saber da tabela.

A validação do RN-014 vive em `clean()` de `Article` e de `Page`: um endereço
reservado por redirecionamento de outro conteúdo é recusado no formulário. O próprio
conteúdo pode voltar ao endereço que já foi dele.

## Consequências

- O leitor que chega por um link antigo cai no conteúdo certo, com 301, inclusive com
  os parâmetros da URL preservados.
- O 410 do arquivamento (RN-008) continua valendo: ele é decidido na view do artigo,
  antes do 404 que acionaria o middleware.
- O administrador pode criar e apagar pares à mão no painel, para migrações de
  endereços antigos de fora do sistema.
- Apagar um par libera o endereço: ele volta a responder 404 e deixa de ser reservado.
- Categorias ainda não geram redirecionamento ao mudar de slug. Quando isso for
  necessário, é a mesma chamada de `record_move()` no `save()`.
