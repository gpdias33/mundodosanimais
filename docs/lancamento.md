# Lista de lançamento

Para percorrer no dia da publicação, de cima para baixo. O roteiro técnico de cada
passo está em [`e6-roteiro.md`](e6-roteiro.md).

Data planejada: ____ / ____ / ______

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

- [ ] `SECRET_KEY` nova, só da produção, com 50+ caracteres.
- [ ] Senha do PostgreSQL longa e única.
- [ ] `.env` da VPS preenchido e **fora do Git** (ele já está no `.gitignore`).
- [ ] Ninguém mais tem cópia desses segredos em conversa, e-mail ou anotação.
- [ ] Servidor de e-mail configurado e testado (recuperação de senha chega).
- [ ] Superusuário criado na VPS, com senha forte.

## 3. Servidor

- [ ] VPS criada, atualizada e com firewall ligado (só 22, 80 e 443).
- [ ] SSH por chave; acesso por senha desligado.
- [ ] Docker e Docker Compose instalados.
- [ ] Projeto em `/opt/mundodosanimais`, com usuário sem privilégio.

## 4. Domínio e HTTPS

- [ ] `mundodosanimais.blog` e `www` apontando para o IP da VPS.
- [ ] Certificado emitido e copiado para `nginx/certs/`.
- [ ] Renovação agendada no `cron`.
- [ ] <https://mundodosanimais.blog> abre com cadeado.
- [ ] `http://` redireciona para `https://`.
- [ ] `www` redireciona para o domínio sem `www`.

## 5. Subir

- [ ] `docker compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build`
      sobe os três serviços.
- [ ] `docker compose ... ps` mostra `healthy` no banco e na aplicação.
- [ ] `https://mundodosanimais.blog/saude/` responde `{"estado": "ok"}`.
- [ ] O banco **não** publica porta: `docker compose ... ps` não mostra `5432->`.
- [ ] `docker compose ... exec web python manage.py check --deploy` sem alertas.
      (No computador ele aponta HSTS e redirecionamento, porque a pilha local é HTTP;
      com a sobreposição de produção já foi conferido: nenhum alerta.)

## 6. Conteúdo

- [ ] Dados carregados (`loaddata`) e contagens conferidas.
- [ ] Mídia copiada; as imagens aparecem nos artigos.
- [ ] Entrada no painel funciona com a sua conta.
- [ ] Grupos existem: `create_groups` (o entrypoint já roda).

## 7. Conferência no ar

Abra o site **no celular** e no computador:

- [ ] Página inicial, categoria, artigo, busca, contato e uma institucional.
- [ ] Formulário de contato envia e a mensagem chega no painel e por e-mail.
- [ ] Um card de produto aparece, com o aviso de link comercial, e o botão leva ao
      marketplace.
- [ ] `https://mundodosanimais.blog/robots.txt` aponta para o sitemap.
- [ ] `https://mundodosanimais.blog/sitemap.xml` abre e lista as seções.
- [ ] Uma página inexistente mostra a 404 do blog.

## 8. Medições do lançamento

- [ ] **Lighthouse móvel** em `https://mundodosanimais.blog/`: desempenho **≥ 90**
      (RNF-001). Se ficar abaixo, o primeiro caminho é enxugar o Bootstrap.
- [ ] Tempo de resposta das páginas públicas abaixo de 500 ms (RNF-002) — já
      confirmado no computador com 1.000 artigos; repita por amostragem no ar.
- [ ] Teste de pesquisa aprimorada do Google, no endereço público, sem erros
      (US-010).

## 9. Backup e monitoramento

- [ ] `crontab -l` mostra backup, expurgo e conferência da mídia.
- [ ] Backup roda à mão uma vez e gera os dois arquivos.
- [ ] Cópia para **fora do servidor** configurada e testada.
- [ ] **Restauração testada antes do lançamento**, com as contagens conferidas
      (RNF-013).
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
