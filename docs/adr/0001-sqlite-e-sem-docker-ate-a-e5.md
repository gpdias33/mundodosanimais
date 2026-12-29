# ADR 0001 — SQLite e sem Docker até a E5

- **Data:** 29/12/2026
- **Situação:** aceita
- **Decisão de origem:** D-20 do PRD

## Contexto

A primeira tentativa da E0 já nasceu com PostgreSQL, Docker Compose, Nginx e
Gunicorn. Isso exigia instalar e configurar infraestrutura antes de existir uma
única tela, e a cada troca de máquina o trabalho recomeçava.

## Decisão

Da E0 à E5, a aplicação roda no computador com ambiente virtual do Python,
`manage.py runserver` e SQLite. PostgreSQL, containers e VPS entram só na E6, a
pedido de Geovani, depois da aplicação pronta e homologada.

O banco é escolhido por `DB_ENGINE`, com `sqlite` como padrão, para que a E6 seja
uma troca de variável e uma migração de dados, não uma reescrita.

## Consequências

- Uma máquina nova roda o projeto seguindo só o README, com Python 3.13 instalado
  (critério de pronto da E0 e RNF-016).
- Até a E5, o código usa apenas recursos do Django que funcionam nos dois bancos,
  sem SQL específico. A busca grava texto normalizado no próprio artigo, em vez de
  usar a busca textual do PostgreSQL.
- O SQLite não impõe o tamanho máximo dos textos, então os limites são validados
  nos formulários e nos modelos.
- Diferenças entre os dois bancos só aparecem na E6 (risco R-11). Por isso, toda a
  suíte de testes é repetida no PostgreSQL antes da publicação.
- Nenhum arquivo de Docker existe no repositório até a E6.
