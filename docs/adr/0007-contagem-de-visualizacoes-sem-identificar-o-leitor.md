# ADR 0007 — Contagem de visualizações sem identificar o leitor

- **Data:** 29/12/2026
- **Situação:** aceita
- **Requisitos:** RF-041; RN-023, RN-026, RN-027; RNF-012

## Contexto

O painel precisa saber quais artigos são mais lidos, e o PRD proíbe gravar IP nos
eventos. Guardar uma linha por visita também faria a tabela crescer rápido sem
necessidade: a decisão editorial usa totais, não visitas individuais.

## Decisão

`ArticleViewDaily` guarda um total por artigo e por dia, somado com `F('count') + 1`
em uma consulta só.

A repetição é detectada por um código temporário: `sha256` da data, da `SECRET_KEY`,
do IP, do agente do navegador e do artigo. O código vai para o cache por 30 minutos e
some sozinho; o IP entra apenas no cálculo e não é gravado em lugar nenhum. A chave do
dia troca à meia-noite, então nada liga uma visita de hoje a uma de amanhã.

Robôs conhecidos (pelo agente) e usuários autenticados não contam.

Falha ao registrar é apenas um aviso em log: a leitura do artigo nunca depende da
métrica.

## Consequências

- Dois leitores atrás do mesmo IP e com o mesmo navegador contam uma vez em 30
  minutos. Para o uso editorial, é aceitável.
- Quem limpa o cache zera a janela de repetição, e a mesma visita pode contar de novo.
- Os totais diários não têm prazo de expurgo (RN-027), porque não identificam
  ninguém.
- Robôs que não se identificam contam como leitor. Medição exata de audiência, se
  for necessária, fica para o GA4 na V3, depois do consentimento (RN-028).
