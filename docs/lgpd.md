# Inventário de dados pessoais (RNF-012, RN-026, RN-027)

Última revisão: 30/12/2026, na homologação da E5.

Este documento diz **quais dados pessoais o blog guarda, para quê, por quanto tempo e
como são apagados**. Ele é a referência para responder a um titular e para a revisão
periódica.

## O que é guardado

| Dado | Onde | Para quê | Base legal | Retenção |
|---|---|---|---|---|
| Nome, e-mail e senha (hash) de quem escreve | `authentication.User` | Entrar no painel e assinar o que publica | Execução de contrato / legítimo interesse | Enquanto a conta existir; desativar encerra o acesso e mantém os artigos |
| Nome, biografia, foto e qualificação do autor | `authors.Author` | Identificar a autoria no site, como exige o OBJ-4 | Legítimo interesse, com o autor ciente | Enquanto o autor tiver artigos |
| Nome, e-mail, assunto e mensagem do leitor | `contacts.ContactMessage` | Responder ao contato | Consentimento do próprio envio | **12 meses**, apagados por `purge_data` |
| Totais de visualização por artigo e dia | `analytics.ArticleViewDaily` | Saber o que é lido | Legítimo interesse | Sem prazo: não identificam ninguém |
| Cliques em links de produtos | `analytics.ProductClick` | Medir o que gera clique | Legítimo interesse | **13 meses**, apagados por `purge_data` |
| Imagens enviadas | `images.MediaImage` | Ilustrar os artigos | Legítimo interesse | Enquanto estiverem em uso |

## O que **não** é guardado

- **IP do leitor.** Ele entra apenas no cálculo de um código temporário, com chave
  trocada todo dia, usado para não contar a mesma visita duas vezes. O código vive no
  cache (30 minutos para visualizações, 10 segundos para cliques) e some sozinho.
- **Cookies de rastreamento.** O MVP não carrega nenhum rastreador de terceiros
  (RN-028). Os únicos cookies são o de sessão e o de CSRF, ambos necessários e
  restritos ao painel e aos formulários.
- **Dados pessoais nos logs.** O log registra o que aconteceu e um código curto da
  origem, nunca o IP, o e-mail ou o conteúdo (RNF-017).
- **Dados de pagamento.** Nada é vendido no blog: a compra acontece no marketplace.

## Canal do titular

O formulário de contato (`/contato/`) e o e-mail de contato publicado no rodapé são o
canal para pedidos de acesso, correção ou exclusão. O aviso de privacidade do
formulário está em `/painel/configuracoes/` e é exibido junto dos campos.

Prazo de resposta proposto: 15 dias corridos.

Como atender um pedido de exclusão:

1. Mensagens de contato daquele e-mail: apagar pelo painel, em `/painel/mensagens/`.
2. Conta interna: desativar o usuário (mantém a autoria dos artigos) ou, se não houver
   artigos, excluir pelo Django Admin.
3. Autor: desativar; se não assina nada, excluir.
4. Nada mais precisa ser procurado — visualizações e cliques não identificam ninguém.

## Expurgo automático

```bash
python manage.py purge_data              # apaga o que passou do prazo
python manage.py purge_data --dry-run    # mostra o que seria apagado
```

Na E6, o `cron` passa a executar este comando diariamente, junto do backup (RNF-013).

Arquivos de mídia sem registro no banco são listados (e, com `--apply`, apagados) por:

```bash
python manage.py clean_media
python manage.py clean_media --apply
```

## O que falta antes do lançamento

- [ ] Publicar as páginas de Política de Privacidade, Política de Cookies e Termos de
      Uso com o texto revisado por Geovani (hoje elas existem como rascunho).
- [ ] Confirmar o prazo de resposta ao titular no texto da Política de Privacidade.
- [ ] Na V3, quando entrarem GA4 e newsletter, rever este inventário: aí passa a
      existir consentimento e dados de terceiros (RF-054 a RF-057).
