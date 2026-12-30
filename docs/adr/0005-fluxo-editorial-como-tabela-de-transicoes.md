# ADR 0005 — Fluxo editorial como tabela de transições

- **Data:** 29/12/2026
- **Situação:** aceita
- **Requisitos:** RF-015, RF-016, RF-018, RF-024; RN-001 a RN-009

## Contexto

O artigo passa por cinco situações e dez passagens possíveis, cada uma com regras
próprias: comentário obrigatório ao devolver, data futura ao agendar, artigo
completo ao publicar, permissão de editor na maioria delas. Espalhar esses `if` por
views e formulários tornaria impossível garantir que a regra vale em todo caminho.

## Decisão

As passagens vivem em um dicionário `TRANSITIONS` em `articles/models.py`, com
`(origem, destino)` como chave e, no valor, o que cada uma exige. `Article.
transition_to()` é o único caminho para mudar a situação: ele valida, grava e
registra o `ArticleEvent`. As views só traduzem erro em mensagem de tela.

`available_transitions(user)` devolve o que aquele perfil pode fazer agora, e é o que
monta as opções do formulário — o menu nunca oferece algo que o servidor recusaria.

A publicação agendada não usa tarefa em segundo plano: `Article.objects.public()`
compara data e hora na consulta (RN-002).

## Consequências

- Uma passagem nova é uma linha na tabela, e o teste que percorre todos os pares
  fora do diagrama passa a cobri-la sozinho.
- Nenhuma mudança de situação fica sem registro de autor, data e hora (RF-024).
- O agendamento funciona sem `cron` e sem fila, o que é condição para rodar só com
  `runserver` até a E5.
- Mudar a situação direto no banco ou no Django Admin contorna as regras. Por isso o
  artigo é trabalhado no painel, e o `ArticleEvent` no Admin é somente leitura.
- `missing_requirements()` devolve a lista do que falta em vez de um booleano, para
  que a tela diga o que preencher (US-006).
