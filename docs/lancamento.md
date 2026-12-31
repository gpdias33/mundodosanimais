# Lista de lançamento

Para percorrer no dia da publicação, de cima para baixo. O roteiro técnico de cada
passo está em [`e6-roteiro.md`](e6-roteiro.md).

Publicado em **31/12/2026**. O site está no ar em <https://mundodosanimais.blog>.

Os itens marcados foram conferidos no servidor nesse dia. Os que seguem em aberto
dependem de você: de um celular na mão, de conta em serviço de terceiros, ou dos
textos e artigos do lançamento.

---

## 1. Antes de tocar no servidor

- [ ] O aceite do MVP (`aceite-mvp.md`) está assinado.
- [ ] `python manage.py test` e `flake8` passam no computador.
- [ ] Os **textos institucionais** estão escritos e publicados: Sobre, Contato,
      Anuncie, Política de Privacidade, Política de Cookies e Termos de Uso.
- [ ] A Política de Privacidade traz o canal do titular e o prazo de resposta, de
      acordo com `lgpd.md`.
- [ ] Os artigos que vão ao ar no lançamento estão publicados ou agendados.
- [ ] O logotipo definitivo está em Configurações (ou você aceita o nome em texto).
- [ ] Arquivos de mídia soltos conferidos: `python manage.py clean_media`.

## 2. Contas e segredos

- [x] `SECRET_KEY` nova, só da produção, com 50+ caracteres.
- [x] Senha do PostgreSQL longa e única.
- [x] `.env` da VPS preenchido e **fora do Git** (ele já está no `.gitignore`).
- [x] Ninguém mais tem cópia desses segredos em conversa, e-mail ou anotação.
- [ ] Servidor de e-mail configurado e testado (recuperação de senha chega).
      **Em aberto:** a conta Hostinger não tem plano de e-mail, e o `EMAIL_*` do
      `.env` está vazio. Os contatos são gravados e aparecem no painel, mas nenhum
      aviso sai — e a recuperação de senha não funciona enquanto isso.
- [x] Superusuário criado na VPS, com senha forte. (Veio do `loaddata`; a senha de
      desenvolvimento foi trocada e as duas contas `@exemplo.com` desativadas.)

## 3. Servidor

- [x] VPS criada, atualizada e com firewall ligado (só 22, 80 e 443).
- [x] SSH por chave; acesso por senha desligado.
- [x] Docker e Docker Compose instalados.
- [x] Projeto em `/opt/mundodosanimais`, com usuário sem privilégio (`blog`).

## 4. Domínio e HTTPS

- [x] `mundodosanimais.blog` e `www` apontando para o IP da VPS.
- [x] Certificado emitido e copiado para `nginx/certs/`. Vence em 31/03/2027.
- [x] Renovação agendada no `cron`, e o ensaio (`--dry-run`) passou.
- [x] <https://mundodosanimais.blog> abre com cadeado.
- [x] `http://` redireciona para `https://`.
- [x] `www` redireciona para o domínio sem `www`.

## 5. Subir

- [x] `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build`
      sobe os três serviços.
- [x] `docker compose ... ps` mostra `healthy` no banco e na aplicação.
- [x] `https://mundodosanimais.blog/saude/` responde `{"estado": "ok"}`.
- [x] O banco **não** publica porta: conferido também de fora, 5432 fechada.
- [x] `docker compose ... exec web python manage.py check --deploy` sem alertas.

## 6. Conteúdo

- [x] Dados carregados (`loaddata`) e contagens conferidas: 6 artigos, 12 imagens,
      7 categorias e 5 páginas.
- [x] Mídia copiada; as imagens aparecem nos artigos.
- [x] Entrada no painel funciona com a sua conta.
- [x] Grupos existem: `Redator`, `Editor` e `Administrador`.

## 7. Conferência no ar

As respostas foram conferidas por requisição. O que depende de **olhar a tela, no
celular**, fica para você:

- [x] Página inicial, categoria, artigo, busca, contato e uma institucional
      respondem 200.
- [ ] As mesmas páginas **abertas no celular**, conferindo o que se vê.
- [x] Formulário de contato envia e a mensagem chega no painel. (Por e-mail, não:
      veja a pendência do item 2.)
- [ ] Um card de produto aparece, com o aviso de link comercial, e o botão leva ao
      marketplace.
- [x] `https://mundodosanimais.blog/robots.txt` aponta para o sitemap.
- [x] `https://mundodosanimais.blog/sitemap.xml` abre e lista as seções.
- [x] Uma página inexistente mostra a 404 do blog.

## 8. Medições do lançamento

- [ ] **Lighthouse móvel** em `https://mundodosanimais.blog/`: desempenho **≥ 90**
      (RNF-001). Se ficar abaixo, o primeiro caminho é enxugar o Bootstrap. Agora dá
      para medir: o Lighthouse não rodava contra a pilha local.
- [x] Tempo de resposta das páginas públicas abaixo de 500 ms (RNF-002): 60 medidas
      no ar, mediana 392 ms e p95 484 ms vistas do Brasil (73 ms e 80 ms no próprio
      servidor). Cumprido, com pouca folga — veja a nota sobre o centro de dados em
      `e6-roteiro.md`.
- [ ] Teste de pesquisa aprimorada do Google, no endereço público, sem erros
      (US-010).

## 9. Backup e monitoramento

- [x] `crontab -l` mostra backup, expurgo, conferência da mídia e renovação do
      certificado.
- [x] Backup roda à mão uma vez e gera os dois arquivos (banco 111 KB, mídia 3,3 MB).
- [ ] Cópia para **fora do servidor** configurada e testada. **Em aberto:** a linha do
      `rclone` segue comentada no `cron`; falta escolher o destino. Até lá, o backup
      mora só no servidor e não protege contra a perda dele (RNF-013).
- [ ] **Restauração testada na VPS**, com as contagens conferidas (RNF-013). Foi
      testada de verdade no computador; repita no servidor.
- [ ] Verificação externa de disponibilidade cadastrada, apontando para `/saude/`,
      com alerta por e-mail (RNF-014).

## 10. Busca do Google

- [ ] Domínio verificado no Search Console.
- [ ] Sitemap enviado.
- [ ] Nenhuma página importante bloqueada por `robots.txt`.

## 11. Depois do lançamento

- [ ] Acompanhar o log no primeiro dia: `docker compose ... logs -f web`.
- [ ] Conferir o primeiro backup automático, no dia seguinte.
- [ ] Marcar a E6 como concluída na seção 12 do PRD.
- [ ] Agendar: medir Core Web Vitals reais depois de 90 dias de tráfego e só então
      fixar as metas de audiência (seção 2 do PRD).
- [ ] Agendar o teste trimestral de restauração.

---

## Se precisar voltar atrás

1. **Problema no código:** `git checkout <commit-anterior>` e subir de novo.
2. **Problema nos dados:** parar a aplicação, restaurar o último backup, subir.
3. **Problema no certificado:** o site continua no ar em HTTP enquanto você emite de
   novo — mas o redirecionamento para HTTPS está ligado, então desligue
   `SECURE_SSL_REDIRECT` temporariamente no `.env` se for preciso.

Os comandos de cada caso estão em `e6-roteiro.md`, na seção "Reversão".
