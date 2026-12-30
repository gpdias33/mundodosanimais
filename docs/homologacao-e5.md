# Homologação local (E5)

Conferência feita em 30/12/2026, no computador, com SQLite — como manda a D-20. O que
depende de HTTPS, de domínio público ou de servidor de produção fica para a E6.

Para repetir a conferência: suba a aplicação, rode `python manage.py test`, `flake8` e
`coverage`, e refaça as medições do navegador descritas aqui.

## Resultado por requisito

| Requisito | Como foi conferido | Resultado |
|---|---|---|
| RNF-001 Core Web Vitals | Lighthouse móvel | **Parcial.** O Lighthouse não grava o trace neste computador (`NO_NAVSTART`, em todas as versões testadas). Medido no navegador: CLS 0, imagens com dimensões declaradas, nenhuma rolagem lateral. A nota em si precisa ser tirada na E6, com HTTPS e compressão |
| RNF-003 Consultas | Testes com `CaptureQueriesContext` comparando 1 item e 9 | **Passa.** Home, categoria, tag, autor, busca, artigo com produtos e listagem do painel: número de consultas constante |
| RNF-004 Imagens | Leitura do HTML e dos arquivos gerados | **Passa.** Tudo em WebP, com `srcset`, largura e altura declaradas, `lazy` fora da primeira tela e `fetchpriority=high` na abertura |
| RNF-005 Responsividade | Medição em 360, 768, 1024 e 1440 px, em 7 páginas | **Passa**, depois de corrigir a rolagem lateral em 768 px |
| RNF-006 Acessibilidade | Lighthouse (axe) em 8 páginas + caminho de teclado | **Passa.** 100/100 nas páginas conferidas; formulário de contato enviado só com o teclado |
| RNF-007 Acesso | Testes automáticos | **Passa.** Bloqueio após 5 tentativas em 15 minutos, validadores de senha, permissão conferida no servidor em cada tela |
| RNF-008 Proteção web | Cabeçalhos da resposta + `check --deploy` | **Passa.** CSP sem `unsafe-inline`, CSRF, HSTS (produção), nosniff, clickjacking, Permissions-Policy. `check --deploy` sem alertas além da chave de teste usada na conferência |
| RNF-009 Uploads | Testes automáticos | **Passa.** Tipo conferido pelo conteúdo, imagem regravada, metadados removidos, nome gerado pelo sistema |
| RNF-011 Antispam | Testes automáticos | **Passa.** Campo-armadilha fora da ordem de tabulação e limite de 5 envios por hora |
| RNF-012 LGPD | `docs/lgpd.md` + testes | **Passa.** Inventário escrito, canal do titular no contato, expurgo por prazo no `purge_data` |
| RNF-015 Qualidade | `coverage` e `flake8` | **Passa.** 383 testes, cobertura 94,6% (meta: 80%), transições e permissões cobertas, lint limpo |
| RNF-017 Logs | Teste automático | **Passa.** O log registra um código da origem, nunca IP, e-mail ou conteúdo |

## O que foi corrigido na homologação

1. **Rolagem lateral em 768 px** em todas as páginas: o e-mail no rodapé não quebrava
   e esticava a página. Endereços longos agora quebram.
2. **Alvo de toque abaixo de 24 px** (WCAG 2.2, 2.5.8) nos links da barra do topo, no
   menu e no botão do menu no celular.
3. **Contraste de 4,3:1** no item atual da trilha de navegação, abaixo do mínimo de
   4,5:1.
4. **Ordem de títulos** quebrada nas listagens e no card de produto (h1 seguido de h3).
5. **Imagem da abertura com 869 KB** em PNG: virou WebP em duas larguras (92 KB e
   31 KB), com `fetchpriority=high`.
6. **Uma consulta a mais** por artigo com produtos: a mesma busca era feita duas vezes.
7. **IP no log** das tentativas de entrada: virou um código derivado da origem.
8. **Estilos no HTML** (`style=`), que a CSP recusa: viraram classes.

## Pendências registradas

- **Nota do Lighthouse (RNF-001).** Medir na E6, no servidor com HTTPS e compressão.
  O `bootstrap.min.css` tem 189 KB sem compressão; com gzip/brotli no Nginx cai para
  cerca de 30 KB. Se mesmo assim a nota ficar abaixo de 90, o caminho é enxugar o
  Bootstrap para o que o blog usa.
- **Arquivos de mídia sem registro.** `python manage.py clean_media` lista 9 arquivos
  (3 MB) na pasta `media/` que nenhum registro usa — provavelmente originais enviados
  à mão. Confira antes de rodar com `--apply`.
- **Textos institucionais.** Sobre, Privacidade, Cookies, Termos e Anuncie estão com
  texto de demonstração. Precisam da redação de Geovani antes do lançamento.
- **Backup e disponibilidade (RNF-013, RNF-014).** São da E6, por dependerem do
  servidor.
- **Teste de pesquisa aprimorada do Google (US-010).** Externo, exige URL pública.
