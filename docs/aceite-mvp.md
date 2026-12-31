# Roteiro de aceite do MVP

Para Geovani percorrer antes de liberar a E6. Cada bloco é uma história do PRD
(seção 7) e termina com um aceite. **Marque `[x]` no que passou** e escreva ao lado o
que precisa mudar no que não passou.

Tempo estimado: cerca de 90 minutos no computador e 20 minutos no celular.

> As telas do painel ficam sob `/painel/`. As do blog são as que o leitor vê.

---

## Antes de começar

### 1. Subir a aplicação

```powershell
cd C:\Sources\Projects\Mundodosanimais
venv\Scripts\Activate.ps1
python manage.py migrate
python manage.py create_groups
python manage.py runserver
```

Abra <http://localhost:8000>. Deixe este terminal aberto: é nele que aparecem os
e-mails do sistema (recuperação de senha e aviso de contato).

### 2. Ter uma conta de cada perfil

O aceite precisa de três contas, para conferir o que cada perfil vê. Se ainda não
tiver, crie assim (uma de cada vez):

```powershell
python manage.py createsuperuser        # a sua conta, que acessa tudo
```

Depois, em `/django-admin/authentication/user/`, crie duas contas e coloque cada uma
no grupo correspondente:

| Conta | Grupo | Marque "acessa o Django Admin" |
|---|---|---|
| redator@teste.local | `Redator` | não |
| editor@teste.local | `Editor` | não |

Senha sugerida para as duas: algo com 10 caracteres ou mais, como `aceite-2026-blog`.

### 3. Como marcar

- `[x]` passou.
- `[ ]` com uma nota ao lado: não passou, e o que você esperava.

---

## Parte 1 — O que o leitor vê

### US-001. Encontrar conteúdo sobre um animal

Abra <http://localhost:8000/>.

- [ ] A barra do topo mostra a frase do site, o e-mail de contato e as redes.
- [ ] A abertura tem a ilustração, o título e os botões **Ler os artigos** e
      **Falar com a gente**; os dois funcionam.
- [ ] A faixa **Escolha a espécie** mostra as categorias ativas, cada uma com a
      ilustração (ou a patinha, quando não houver).
- [ ] A página inicial mostra **só artigos públicos** — nenhum rascunho aparece.
- [ ] Um bloco sem conteúdo não aparece (se não houver destaques, não existe a seção
      "Destaques").
- [ ] Clicando em **Cães**, vejo os artigos de Cães **e das subcategorias** dela.
- [ ] Na categoria, até 12 artigos por página; havendo mais, a paginação aparece e
      funciona.
- [ ] Uma categoria **sem artigos** mostra uma mensagem e links para outras
      categorias. Se todas as suas categorias tiverem artigo, crie uma nova no painel
      (por exemplo "Roedores") e abra a página dela.
- [ ] <http://localhost:8000/categorias/caes/pagina-que-nao-existe/> responde "página
      não encontrada".

**Aceite da US-001:** [ ] aceito  [ ] ajustar: ______________________

### US-002. Ler um artigo

Abra um artigo pela página inicial.

- [ ] Autor e data de publicação aparecem **antes** do texto.
- [ ] A data de atualização só aparece quando existe (um artigo recém-publicado não a
      mostra).
- [ ] A trilha no topo leva de volta à categoria e ao início.
- [ ] A imagem de destaque aparece com legenda e crédito, quando preenchidos.
- [ ] O texto tem subtítulos, listas e tabela; **a tabela rola dentro do próprio
      espaço**, sem empurrar a página.
- [ ] As tags no fim do artigo levam à página da tag.
- [ ] Em **Leia também** aparecem até 4 artigos, nenhum deles o próprio artigo nem um
      rascunho.
- [ ] O bloco **Compartilhar** tem WhatsApp, Facebook, X e **Copiar link**; o botão do
      WhatsApp abre com o título e o endereço do artigo.
- [ ] **Copiar link** copia o endereço e avisa "Link copiado".
- [ ] Em um artigo marcado como tema sensível, o aviso com o nome do revisor aparece
      antes do texto e as fontes aparecem no fim.

**Aceite da US-002:** [ ] aceito  [ ] ajustar: ______________________

### US-003. Buscar

Use a busca do topo ou <http://localhost:8000/busca/>.

- [ ] Buscar `racao` (sem cedilha e sem til) encontra artigos com "ração".
- [ ] Um artigo que tem a palavra **no título** aparece antes de outro que só a tem no
      meio do texto.
- [ ] Busca vazia não dá erro: a página pede uma palavra.
- [ ] Busca sem resultado ("tratores") mostra a mensagem e sugere categorias.
- [ ] O contador de resultados bate com o que a lista mostra.

**Aceite da US-003:** [ ] aceito  [ ] ajustar: ______________________

### US-004. Falar com o blog

Abra <http://localhost:8000/contato/>.

- [ ] Enviar com os campos vazios mostra o erro **junto de cada campo** e mantém o que
      já estava digitado.
- [ ] Um e-mail inválido (`abc`) é recusado com mensagem clara.
- [ ] Enviando corretamente, você cai na página de confirmação; **recarregar essa
      página não reenvia** a mensagem.
- [ ] O aviso de privacidade aparece acima do botão, com link para a Política de
      Privacidade (se a página estiver publicada).
- [ ] No terminal do `runserver` aparece o aviso por e-mail da mensagem nova.
- [ ] A mensagem aparece em `/painel/mensagens/` (entre com a sua conta: essa tela é
      só do Administrador).

**Aceite da US-004:** [ ] aceito  [ ] ajustar: ______________________

### Páginas institucionais e erros

- [ ] <http://localhost:8000/sobre/> abre, e o rodapé lista as páginas publicadas.
- [ ] Uma página **não publicada** responde "página não encontrada".
- [ ] <http://localhost:8000/endereco-inventado/> mostra a 404 do blog, **com busca e
      categorias**.
- [ ] A página do autor (<http://localhost:8000/autores/ana-lima/>) mostra a
      biografia, a foto e os artigos dele.

**Aceite:** [ ] aceito  [ ] ajustar: ______________________

---

## Parte 2 — O painel

### US-005. Escrever um artigo (entre como **redator**)

Entre em <http://localhost:8000/painel/entrar/> com `redator@teste.local`.

- [ ] O menu mostra **Artigos**, **Imagens** e **Produtos** — e só isso.
- [ ] Digitando o endereço direto, estas telas respondem "acesso negado":
      `/painel/configuracoes/`, `/painel/artigos/destaques/` e `/painel/mensagens/`.
      (Categorias e Imagens o redator **pode** abrir, só para consulta: ele não vê os
      botões de criar ou editar categoria.)
- [ ] Em **Imagens → Enviar imagem**: um arquivo que não é imagem é recusado **com o
      motivo**; um PNG ou JPG de até 5 MB é aceito.
- [ ] A imagem enviada aparece na biblioteca já convertida (abra os dados dela: o
      arquivo termina em `.webp` e existem versões redimensionadas).
- [ ] O texto alternativo é obrigatório.
- [ ] Em **Artigos → Novo artigo**, consigo salvar um rascunho **só com o título**.
- [ ] Na tela do artigo, o bloco "Situação" lista **o que falta** para publicar.
- [ ] Preencho resumo, conteúdo, categoria, autor e imagem de destaque e salvo.
- [ ] Colando `<script>alert(1)</script>` no conteúdo e salvando, o trecho **some**.
- [ ] **Pré-visualizar** mostra o artigo como ele ficará.
- [ ] Abrindo o endereço de um artigo de **outro** redator, a resposta é "acesso
      negado" (403). Para testar, peça o endereço de um artigo criado pelo editor.
- [ ] **Enviar para revisão** funciona; depois disso **não consigo mais editar** o
      artigo.

**Aceite da US-005:** [ ] aceito  [ ] ajustar: ______________________

### US-006. Revisar e publicar (entre como **editor**)

Saia e entre com `editor@teste.local`.

- [ ] O artigo enviado pelo redator aparece em **Artigos**, com situação "Em revisão".
- [ ] **Devolver ao redator** exige comentário; sem comentário, não deixa.
- [ ] O comentário aparece para o redator na tela do artigo dele.
- [ ] Um artigo **incompleto** não é publicado, e a tela diz o que falta.
- [ ] Um artigo de **tema sensível sem fonte ou sem revisor** não é publicado.
- [ ] **Aprovar e agendar** exige data no futuro; uma data no passado é recusada.
- [ ] Agendando para **daqui a 2 minutos**, o artigo **não** aparece no blog; passados
      os 2 minutos, ele aparece sozinho, sem ninguém mexer.
- [ ] **Publicar agora** coloca o artigo no ar imediatamente.
- [ ] Marcando **revisão relevante** ao publicar de novo, a data de atualização passa
      a aparecer para o leitor.
- [ ] O **Histórico** na tela do artigo registra cada mudança, com quem fez e quando.
- [ ] Mudando o endereço (slug) de um artigo publicado, o endereço antigo passa a
      **redirecionar** para o novo (cole o endereço antigo no navegador).
- [ ] **Arquivar** tira o artigo das listagens e da busca; o endereço responde
      "conteúdo retirado". Arquivando **com substituto**, o endereço leva ao
      substituto.
- [ ] Não existe excluir artigo — só arquivar.

**Aceite da US-006:** [ ] aceito  [ ] ajustar: ______________________

### US-007. Organizar o blog (ainda como **editor**)

- [ ] Em **Categorias**, crio uma categoria nova e ela aparece no menu do blog **sem
      mexer em código**.
- [ ] Consigo criar uma subcategoria dentro dela; o sistema **impede** criar um
      terceiro nível.
- [ ] Tentando excluir uma categoria em uso, a tela diz **quantos artigos** ela tem e
      sugere desativar.
- [ ] Desativando uma categoria, ela some do menu e a página dela responde "não
      encontrada".
- [ ] Em **Tags**, crio e excluo uma tag; excluir **não apaga artigo nenhum**.
- [ ] Em **Autores**, cadastro um autor com nome, qualificação, foto e biografia.
- [ ] Tentando excluir um autor que assina artigos, a tela sugere desativar.
- [ ] Em **Destaques**, marco dois artigos, defino a ordem e vejo a mesma ordem na
      página inicial.

**Aceite da US-007:** [ ] aceito  [ ] ajustar: ______________________

### US-008 e US-009. Produtos e cliques (entre com a **sua conta**)

- [ ] Em **Marketplaces**, cadastro um marketplace com modo de link e permissão de
      preço.
- [ ] Em **Produtos**, cadastro um produto; endereços que não sejam `https` são
      recusados.
- [ ] O produto mostra a referência pronta para copiar: `[[produto:...]]`.
- [ ] Colando essa referência no conteúdo de um artigo publicado, o **card aparece**
      no lugar certo.
- [ ] O **aviso de link comercial** aparece antes do primeiro card e dentro de cada
      card.
- [ ] O preço só aparece quando o marketplace permite **e** a verificação tem menos de
      7 dias.
- [ ] Usando o mesmo produto em **dois artigos** e trocando o link de afiliado no
      cadastro, **os dois artigos passam a usar o link novo**.
- [ ] **Desativando** o produto, o card some dos artigos **sem deixar buraco** nem
      link quebrado no texto.
- [ ] Clicando no botão do card (abre o marketplace em outra aba) e voltando, o clique
      aparece em **Relatório de cliques**.
- [ ] No relatório, consigo filtrar por produto, por artigo e por período.
- [ ] **Exportar CSV** baixa o arquivo, e ele abre no Excel com os acentos corretos.
- [ ] O relatório diz, em algum lugar visível, que **clique não é venda**.

**Aceite da US-008 e US-009:** [ ] aceito  [ ] ajustar: ______________________

### US-010. SEO

- [ ] Abrindo um artigo e usando "Exibir código-fonte" (Ctrl+U), o `<title>` e a
      descrição vêm do título e do resumo quando os campos de SEO estão vazios.
- [ ] Preenchendo título e descrição de SEO no artigo, o código-fonte passa a mostrar
      os valores preenchidos.
- [ ] <http://localhost:8000/sitemap.xml> abre e lista as seções.
- [ ] <http://localhost:8000/sitemap-artigos.xml> traz **só** artigos públicos — nada
      de rascunho, agendado para o futuro ou arquivado.
- [ ] Um artigo publicado agora aparece no sitemap **na hora**.
- [ ] <http://localhost:8000/robots.txt> bloqueia `/painel/`, `/django-admin/` e
      `/busca/`, e aponta para o sitemap.

**Aceite da US-010:** [ ] aceito  [ ] ajustar: ______________________

### US-011. Acompanhar a operação (ainda com a **sua conta**)

- [ ] A tela inicial do painel mostra números reais: artigos por situação, próximas
      publicações, mais lidos e cliques.
- [ ] Entrando como **redator**, os números são apenas dos artigos dele.
- [ ] Em **Páginas**, o botão "Criar as institucionais que faltam" cria Sobre,
      Contato, Anuncie, Privacidade, Cookies e Termos como rascunho.
- [ ] Em **Configurações**, mudo o nome do site, a frase, o e-mail e as redes, e a
      mudança aparece no blog.
- [ ] Subindo um logotipo na biblioteca e escolhendo-o em Configurações, ele
      substitui o nome em texto no cabeçalho e no rodapé.
- [ ] Em **Usuários e grupos**, desativo uma conta: ela não entra mais, e os artigos
      dela continuam no ar.
- [ ] Entrando com o redator e digitando <http://localhost:8000/painel/configuracoes/>,
      a resposta é "acesso negado" — o menu esconde, e o servidor também barra.

**Aceite da US-011:** [ ] aceito  [ ] ajustar: ______________________

### Entrada e senha (RF-012)

- [ ] Errando a senha 5 vezes seguidas, a entrada é bloqueada com aviso, e o aviso diz
      quanto tempo esperar.
- [ ] **Esqueci minha senha** envia o e-mail (aparece no terminal); o link no e-mail
      abre a tela de nova senha e a troca funciona.
- [ ] Uma senha curta (menos de 10 caracteres) é recusada com explicação.

**Aceite:** [ ] aceito  [ ] ajustar: ______________________

---

## Parte 3 — No celular

Abra o blog no seu celular, na mesma rede, por `http://SEU-IP:8000` (descubra o IP com
`ipconfig` e suba o servidor com `python manage.py runserver 0.0.0.0:8000`; acrescente
o IP em `ALLOWED_HOSTS` no `.env`).

- [ ] Página inicial: nada fica cortado e **não existe rolagem para o lado**.
- [ ] O menu vira o botão de três riscos e abre com as categorias.
- [ ] A busca do topo funciona.
- [ ] A leitura do artigo é confortável, e a tabela rola dentro do próprio espaço.
- [ ] O card de produto cabe na tela, com o botão fácil de tocar.
- [ ] O formulário de contato é preenchível e envia.
- [ ] O painel abre e dá para trabalhar (listas rolam para o lado dentro da tabela,
      não a página inteira).

**Aceite do celular:** [ ] aceito  [ ] ajustar: ______________________

---

## Parte 4 — Conferências rápidas (opcional)

Se quiser conferir por conta própria o que foi verificado na E5:

```powershell
python manage.py test            # 383 testes
flake8                           # estilo de código
python manage.py check --deploy  # conferência de segurança
python manage.py clean_media     # arquivos de mídia sem registro
python manage.py purge_data --dry-run   # o que o expurgo apagaria
```

- [ ] `python manage.py test` termina com `OK`.
- [ ] `flake8` não imprime nada.
- [ ] `check --deploy` não aponta alertas (com `DEBUG=False` e uma `SECRET_KEY`
      própria no `.env`).

---

## Pendências já conhecidas (não contam como defeito)

Estão registradas em `docs/homologacao-e5.md`:

1. **Textos institucionais** (Sobre, Privacidade, Cookies, Termos, Anuncie) estão com
   conteúdo de demonstração e dependem da sua redação.
2. **Nota do Lighthouse** (RNF-001) não pôde ser tirada neste computador; fica para a
   E6, com HTTPS e compressão.
3. **Nove arquivos** na pasta `media/` sem registro no banco, provavelmente originais
   colocados à mão. Confira antes de apagar com `clean_media --apply`.
4. **Backup, disponibilidade e monitoramento** (RNF-013, RNF-014) são da E6.
5. **Teste de pesquisa aprimorada do Google** exige endereço público: E6.

---

## Fechamento

Quando todos os aceites acima estiverem marcados:

- [ ] Marcar `E5. Homologação local` como concluída na seção 12 do PRD.
- [ ] Registrar aqui a data do aceite: ____ / ____ / ______
- [ ] Liberar a E6 (PostgreSQL, Docker, VPS, HTTPS, backup e monitoramento).

O que não passar vira uma lista de ajustes antes da E6 — me mande as notas que você
escreveu ao lado de cada item.
