# PRD: Mundo dos Animais

| | |
|---|---|
| **Produto** | Mundo dos Animais, blog editorial sobre animais |
| **Versão** | 1.5 |
| **Data** | 29/12/2026 |
| **Responsável** | Geovani Dias |
| **Domínio** | `mundodosanimais.blog` |
| **Documentos de origem** | `Documento_de_Visao_Mundo_dos_Animais.pdf` (Visão) e `prompt_mundo_dos_animais.pdf` (Prompt Mestre) |

**Como ler este documento.** O MVP é a primeira versão publicável, a V2 traz publicidade e a V3 traz relacionamento com leitores e integrações. Os identificadores (RF, RNF, RN, US, D) são estáveis e não devem ser reutilizados. O que os documentos de origem não definiam foi preenchido com uma opção padrão e está na [seção 14](#14-decisões), para você confirmar ou trocar.

## Sumário

1. [Visão do produto](#1-visão-do-produto)
2. [Objetivos e métricas](#2-objetivos-e-métricas)
3. [Público e perfis](#3-público-e-perfis)
4. [Escopo por versão](#4-escopo-por-versão)
5. [Requisitos funcionais](#5-requisitos-funcionais)
6. [Regras de negócio](#6-regras-de-negócio)
7. [Histórias de usuário e critérios de aceite](#7-histórias-de-usuário-e-critérios-de-aceite)
8. [Requisitos não funcionais](#8-requisitos-não-funcionais)
9. [Navegação, URLs e interface](#9-navegação-urls-e-interface)
10. [Arquitetura](#10-arquitetura)
11. [Modelo de dados](#11-modelo-de-dados)
12. [Plano de entregas](#12-plano-de-entregas)
13. [Riscos](#13-riscos)
14. [Decisões](#14-decisões)
15. [Rastreabilidade](#15-rastreabilidade)
16. [Próximos passos](#16-próximos-passos)
17. [Glossário e referências](#17-glossário-e-referências)

---

## 1. Visão do produto

O Mundo dos Animais é um blog responsivo com informações, orientações de criação, curiosidades e comportamento animal. Ele reúne conteúdo acessível, organizado por espécie e tema, com autoria identificada e leitura confortável.

**Problema do leitor.** Quem cria ou gosta de animais precisa de orientação clara e confiável, fácil de encontrar.

**Problema de quem publica.** O responsável precisa criar, revisar, agendar e monetizar conteúdo sem mexer no código.

**Princípio orientador.** Primeiro, um portal editorial confiável, rápido e útil. Depois, monetização transparente e mensurável. A solução deve ser simples de operar e modular para crescer.

## 2. Objetivos e métricas

| ID | Objetivo | Como medir |
|---|---|---|
| OBJ-1 | Publicar e organizar artigos sem alterar código | Artigos publicados por mês; publicação feita inteiramente pelo painel |
| OBJ-2 | Facilitar a descoberta de conteúdo | Visualizações por artigo; buscas sem resultado |
| OBJ-3 | Atrair leitores por busca orgânica | Impressões, cliques e páginas indexadas no Search Console |
| OBJ-4 | Transmitir confiança | Artigos com autor e data (100%); artigos sensíveis com fonte e revisor (100%) |
| OBJ-5 | Gerar receita com transparência | Cliques em links de produtos; na V2, impressões e cliques de banners |
| OBJ-6 | Manter base segura, testável e simples de operar | Metas da [seção 8](#8-requisitos-não-funcionais) |

As metas numéricas de audiência e receita ainda não existem. Sugestão: medir os 90 primeiros dias no ar e só então fixá-las. O projeto não promete posição no Google nem volume de tráfego.

## 3. Público e perfis

**Leitores:** tutores de animais domésticos, criadores, estudantes e curiosos sobre espécies.

**Perfis do sistema:**

| Perfil | O que faz | Versão |
|---|---|---|
| Visitante | Navega, busca, lê, compartilha, clica em ofertas e envia contato | MVP |
| Redator (o "Autor" da Visão) | Cria e edita os próprios artigos e os envia para revisão | MVP |
| Editor | Revisa, agenda, publica, arquiva e organiza o conteúdo de todos | MVP |
| Administrador | Acessa tudo: usuários, permissões, configurações e módulos comerciais | MVP |
| Responsável comercial | Gerencia links de produtos, anunciantes, campanhas, banners e relatórios comerciais | V2 |
| Moderador | Gerencia comentários e denúncias | V3 |
| Assinante | Recebe a newsletter após confirmar o e-mail | V3 |

**Permissões no MVP:**

| Ação | Redator | Editor | Administrador |
|---|:---:|:---:|:---:|
| Criar artigo | Sim | Sim | Sim |
| Editar artigo | Só os próprios, em rascunho | Todos | Todos |
| Enviar para revisão | Só os próprios | Sim | Sim |
| Aprovar, agendar, publicar, arquivar, destacar | Não | Sim | Sim |
| Enviar imagens | Sim | Sim | Sim |
| Gerenciar categorias, tags e autores | Não | Sim | Sim |
| Inserir produto existente em artigo | Só nos próprios, em rascunho | Sim | Sim |
| Cadastrar produtos e marketplaces | Não | Não | Sim |
| Ver relatório de cliques e mensagens de contato | Não | Não | Sim |
| Gerenciar páginas institucionais, usuários e configurações | Não | Não | Sim |

## 4. Escopo por versão

| Área | MVP | V2: publicidade | V3: relacionamento |
|---|---|---|---|
| Portal público | Início, categorias, tags, artigo, busca, institucionais, 404 | Espaços publicitários, página Anuncie completa | Comentários |
| Editorial | Artigos, imagens, revisão, agendamento, destaques | Marcação de conteúdo patrocinado | Automação editorial, se justificada |
| Receita | Links de produtos nos artigos e registro de cliques | Anunciantes, campanhas, banners, patrocínios | AdSense, após aprovação da plataforma |
| Relacionamento | Formulário de contato, compartilhamento | | Newsletter com provedor externo |
| Métricas | Visualizações e cliques em links de produtos | Impressões e cliques de banners, relatórios | GA4, com consentimento |
| SEO | Completo | Mantido | Mantido |

O Search Console entra já na publicação do MVP, porque exige apenas verificar o domínio.

**Fora do escopo das três versões:** programa de afiliados próprio, com cadastro ou comissão de terceiros; loja virtual ou pagamento no site, aplicativo móvel, fórum ou rede social, consulta veterinária, outros idiomas, envio próprio de e-mail em massa, API pública e microsserviços.

## 5. Requisitos funcionais

Prioridade: **M** = obrigatório na versão indicada, **D** = desejável (pode sair sem impedir o lançamento).

### 5.1 Portal público

| ID | Requisito | Versão | Prior. |
|---|---|---|:---:|
| RF-001 | Página inicial com destaques, artigos recentes, populares e acesso às categorias | MVP | M |
| RF-002 | Página de categoria e subcategoria com descrição e artigos paginados, do mais novo ao mais antigo | MVP | M |
| RF-003 | Página de tag com artigos paginados | MVP | M |
| RF-004 | Página de artigo com título, resumo, autor, datas, imagem de destaque, conteúdo, categoria, tags e trilha de navegação | MVP | M |
| RF-005 | Até 4 artigos relacionados: primeiro os escolhidos à mão, depois os da mesma categoria ou com tags em comum | MVP | M |
| RF-006 | Compartilhamento por WhatsApp, Facebook, X e cópia do link, sem scripts de terceiros | MVP | M |
| RF-007 | Busca por título, resumo, conteúdo, categoria e tags, sem diferenciar acentos ou maiúsculas, com paginação e estado vazio que sugira categorias | MVP | M |
| RF-008 | Páginas Sobre, Contato, Anuncie, Política de Privacidade, Política de Cookies e Termos de Uso, editáveis no painel | MVP | M |
| RF-009 | Formulário de contato com validação, antispam e confirmação; a mensagem fica no painel e gera aviso por e-mail | MVP | M |
| RF-010 | Páginas de erro 404 e 500 personalizadas; a 404 oferece busca e categorias | MVP | M |
| RF-011 | Página pública do autor com biografia e artigos | MVP | D |

### 5.2 Gestão editorial

| ID | Requisito | Versão | Prior. |
|---|---|---|:---:|
| RF-012 | Login, logout e recuperação de senha para usuários internos | MVP | M |
| RF-013 | Criar, editar, listar, filtrar e arquivar artigos | MVP | M |
| RF-014 | Editor com subtítulos, listas, citações, tabelas, links, imagens com legenda e vídeo incorporado de fontes permitidas | MVP | M |
| RF-015 | Fluxo de status: rascunho, em revisão, agendado, publicado e arquivado | MVP | M |
| RF-016 | Publicação imediata ou agendada no horário de Brasília | MVP | M |
| RF-017 | Pré-visualização do artigo restrita a usuários autorizados | MVP | M |
| RF-018 | Devolução ao redator com comentário do editor | MVP | M |
| RF-019 | Criar, renomear, ordenar, desativar e hierarquizar categorias em até dois níveis; criar, renomear e excluir tags | MVP | M |
| RF-020 | Cadastro de autores com nome, foto, biografia e qualificação | MVP | M |
| RF-021 | Biblioteca de imagens com validação, versões redimensionadas, texto alternativo, legenda, crédito e licença | MVP | M |
| RF-022 | Marcar e ordenar artigos em destaque | MVP | M |
| RF-023 | Marcar artigo como tema sensível (saúde, alimentação, comportamento ou manejo), com fontes, revisor e aviso ao leitor | MVP | M |
| RF-024 | Registro de quem mudou o status ou o endereço do artigo e quando | MVP | M |
| RF-025 | Histórico de versões do texto, com restauração | V3 | D |

### 5.3 Links de produtos

O blog não tem programa de afiliados. Nos artigos, Geovani pode incluir links de produtos que ele divulga como afiliado de marketplaces. A compra acontece no marketplace, e nada é vendido no blog.

| ID | Requisito | Versão | Prior. |
|---|---|---|:---:|
| RF-026 | Cadastro dos marketplaces de destino, com o modo de link e a permissão de exibir preço de cada um | MVP | M |
| RF-027 | Cadastro manual de produtos: nome, descrição, imagem, categoria, marketplace, URL do produto, link de afiliado de Geovani, texto do botão, observações e status | MVP | M |
| RF-028 | Preço opcional, com moeda, data da última verificação e aviso de que pode mudar | MVP | D |
| RF-029 | Inserir o produto no artigo pela referência ao cadastro, como card no texto ou bloco ao final | MVP | M |
| RF-030 | Aviso de link comercial visível antes do primeiro produto do artigo e em cada card | MVP | M |
| RF-031 | Registro de cliques por produto e artigo, sem identificar o leitor | MVP | M |
| RF-032 | Relatório de cliques por produto, artigo e período, com exportação CSV | MVP | M |

### 5.4 SEO

| ID | Requisito | Versão | Prior. |
|---|---|---|:---:|
| RF-033 | Slug legível, único e editável, gerado a partir do título | MVP | M |
| RF-034 | Título e descrição de SEO por artigo, categoria e página, com valor automático quando vazios | MVP | M |
| RF-035 | URL canônica, Open Graph e metadados de compartilhamento | MVP | M |
| RF-036 | Sitemap XML dinâmico e `robots.txt` | MVP | M |
| RF-037 | Dados estruturados `BlogPosting`, `BreadcrumbList` e `Organization` | MVP | M |
| RF-038 | Redirecionamento 301 automático quando muda o slug de conteúdo publicado | MVP | M |

### 5.5 Painel e métricas

| ID | Requisito | Versão | Prior. |
|---|---|---|:---:|
| RF-039 | Painel próprio, separado da área pública, com menu conforme a permissão | MVP | M |
| RF-040 | Tela inicial do painel com dados reais: artigos por status, próximos agendamentos, mais lidos e cliques em links de produtos | MVP | M |
| RF-041 | Contagem de visualizações por artigo e dia | MVP | M |
| RF-042 | Configurações gerais: nome, logotipo, redes sociais, e-mail de contato e textos de aviso | MVP | M |
| RF-043 | Gestão de usuários e grupos pelo Django Admin, restrita ao Administrador | MVP | M |

### 5.6 Publicidade e patrocínio (V2)

| ID | Requisito | Versão | Prior. |
|---|---|---|:---:|
| RF-044 | Cadastro de anunciantes e patrocinadores, com marca, site e contato comercial | V2 | M |
| RF-045 | Campanhas com anunciante, período, situação e observações | V2 | M |
| RF-046 | Banners com imagem, texto alternativo, destino, formato, campanha e status | V2 | M |
| RF-047 | Posições configuráveis: topo e meio da página inicial, barra lateral, dentro e final do artigo, rodapé | V2 | M |
| RF-048 | Veiculação automática pelo período, com rodízio quando houver mais de um banner na posição | V2 | M |
| RF-049 | Limite opcional de impressões ou cliques por banner | V2 | D |
| RF-050 | Registro de impressões e cliques de banners | V2 | M |
| RF-051 | Relatórios por anunciante, campanha, banner, posição e período | V2 | M |
| RF-052 | Artigo ou área com patrocinador, vigência e identificação visível | V2 | M |

### 5.7 Relacionamento e integrações (V3)

| ID | Requisito | Versão | Prior. |
|---|---|---|:---:|
| RF-053 | Comentários com moderação prévia, antispam, denúncia e desativação por artigo | V3 | M |
| RF-054 | Newsletter com consentimento registrado, confirmação por e-mail e descadastro em um clique | V3 | M |
| RF-055 | Envio por provedor externo, isolado em uma camada de serviço, e exportação de contatos restrita ao Administrador | V3 | M |
| RF-056 | Aviso de cookies com aceitar, rejeitar e gerenciar preferências; obrigatório antes de qualquer rastreador não essencial | V3 | M |
| RF-057 | Integração com GA4, carregada somente após consentimento | V3 | D |
| RF-058 | Espaços para Google AdSense, após aprovação da plataforma | V3 | D |

## 6. Regras de negócio

### Publicação

| ID | Regra |
|---|---|
| RN-001 | O artigo só é público se estiver **publicado** ou **agendado com data já alcançada**. Em qualquer outro caso, a URL responde 404 a quem não tem permissão. |
| RN-002 | A visibilidade do agendado é decidida na consulta, comparando data e hora. A publicação não depende de tarefa em segundo plano. |
| RN-003 | O redator edita somente os próprios artigos em rascunho. Durante a revisão, o artigo fica bloqueado para ele. |
| RN-004 | Editor e Administrador podem publicar ou agendar direto do rascunho, o que atende a uma operação de uma pessoa só. |
| RN-005 | Para sair do rascunho para agendado ou publicado, são obrigatórios: título, slug, resumo, conteúdo, categoria, autor e imagem de destaque com texto alternativo. |
| RN-006 | Artigo de tema sensível só é publicado com ao menos uma fonte e um revisor humano identificado, com nome e qualificação corretos. O revisor atual é Ricardo Cardoso, Técnico Veterinário. A página exibe a orientação de procurar um médico-veterinário ou profissional habilitado. |
| RN-007 | A data de atualização exibida ao leitor muda apenas quando o editor marca a revisão como relevante, não a cada correção de digitação. |
| RN-008 | Artigo arquivado sai de listagens, busca e sitemap. A URL responde 410, ou 301 se for indicado um substituto. |
| RN-009 | Artigos não são excluídos pelo painel, apenas arquivados. |

### Organização

| ID | Regra |
|---|---|
| RN-010 | Cada artigo tem uma categoria principal, que pode ser uma subcategoria, e quantas tags forem necessárias. |
| RN-011 | A página de uma categoria inclui os artigos das subcategorias. |
| RN-012 | Categoria com artigos ou subcategorias não pode ser excluída. É preciso mover o conteúdo antes ou desativá-la. |
| RN-013 | Categorias iniciais: Cães, Gatos, Cavalos, Peixes e Galinhas. |
| RN-014 | Um slug antigo reservado por redirecionamento não pode ser usado por outro conteúdo. Redirecionamentos não formam cadeias. |

### Comercial

| ID | Regra |
|---|---|
| RN-015 | O artigo guarda a referência ao produto, nunca o link de afiliado. Trocar o link no cadastro atualiza todos os artigos. |
| RN-016 | Produto inativo deixa de aparecer nos artigos sem deixar espaço vazio nem link quebrado. |
| RN-017 | Links de produtos, banners e patrocínios usam `rel="sponsored nofollow noopener"`. |
| RN-018 | O modo padrão é o **link direto** para o marketplace, com o clique registrado em paralelo. O redirecionamento interno só é ativado se as regras do marketplace o permitirem. |
| RN-019 | O preço só aparece se o marketplace permitir e se a última verificação tiver até 7 dias. Caso contrário, o card mostra apenas o botão. |
| RN-020 | Clique não é venda nem comissão. Os relatórios exibem essa ressalva; vendas e comissões são conferidas na conta de Geovani em cada marketplace. |
| RN-021 | Todo anúncio leva o rótulo "Publicidade", e todo conteúdo pago leva "Conteúdo patrocinado" antes do título. |
| RN-022 | Banner só é veiculado com banner, campanha e posição ativos e dentro do período. Posição sem banner não ocupa espaço. |

### Métricas e privacidade

| ID | Regra |
|---|---|
| RN-023 | Visualização é uma abertura da página do artigo em um navegador. Repetições do mesmo leitor em 30 minutos contam uma vez. Robôs conhecidos e usuários internos não contam. |
| RN-024 | Cliques repetidos no mesmo item em 10 segundos contam uma vez. |
| RN-025 | Na V2, a impressão conta quando ao menos 50% do banner fica visível por 1 segundo. |
| RN-026 | O IP não é gravado nos eventos. A repetição é detectada por um código temporário com chave trocada diariamente e descartado ao vencer o intervalo. |
| RN-027 | Retenção proposta: eventos de clique por 13 meses, mensagens de contato por 12 meses e totais diários sem prazo. |
| RN-028 | Nenhum rastreador não essencial é carregado antes do consentimento. O MVP não usa nenhum. |

### Ciclo de vida do artigo

```mermaid
stateDiagram-v2
    [*] --> Rascunho
    Rascunho --> EmRevisao: enviar para revisão
    EmRevisao --> Rascunho: devolver com comentário
    EmRevisao --> Agendado: aprovar com data futura
    EmRevisao --> Publicado: aprovar e publicar
    Rascunho --> Agendado: editor agenda
    Rascunho --> Publicado: editor publica
    Agendado --> Rascunho: cancelar agendamento
    Agendado --> Publicado: data alcançada
    Publicado --> Arquivado: arquivar
    Arquivado --> Rascunho: reabrir
```

## 7. Histórias de usuário e critérios de aceite

### MVP

**US-001. Encontrar conteúdo sobre um animal.** Como visitante, quero navegar por categorias para achar artigos sobre a espécie que me interessa. *(RF-001, RF-002, RF-003, RF-011)*
- A página inicial mostra apenas artigos públicos, e um bloco sem conteúdo não aparece.
- Ao abrir "Cães", vejo artigos da categoria e das subcategorias, 12 por página.
- Uma categoria sem artigos mostra uma mensagem e links para outras categorias.
- Uma página de listagem que não existe responde 404.

**US-002. Ler um artigo.** Como visitante, quero ler com conforto no celular e saber quem escreveu. *(RF-004, RF-005, RF-006)*
- Autor e data de publicação aparecem antes do texto; a data de atualização aparece se existir.
- Em tela de 360 px não há rolagem horizontal da página, e tabelas largas rolam dentro do próprio espaço.
- Os relacionados nunca incluem o próprio artigo nem artigos não públicos.
- O botão do WhatsApp abre com o título e a URL canônica.

**US-003. Buscar.** Como visitante, quero pesquisar por palavras para achar uma resposta. *(RF-007)*
- "racao" encontra artigos com "ração".
- Resultado no título aparece antes de resultado apenas no corpo do texto.
- Busca vazia não gera erro, e busca sem resultado sugere categorias.
- A página de resultados tem `noindex`.

**US-004. Falar com o blog.** Como visitante, quero enviar uma mensagem. *(RF-008, RF-009, RF-010)*
- Nome, e-mail e mensagem são obrigatórios; o erro aparece junto do campo e preserva o que foi digitado.
- Após o envio, vejo a confirmação, e recarregar a página não reenvia a mensagem.
- Se o aviso por e-mail falhar, a mensagem continua salva no painel.
- O formulário informa a finalidade dos dados e traz link para a Política de Privacidade.

**US-005. Escrever um artigo.** Como redator, quero escrever, ilustrar e enviar para revisão. *(RF-012, RF-013, RF-014, RF-017, RF-020, RF-021)*
- Consigo salvar um rascunho apenas com o título.
- Imagem inválida ou acima do limite é recusada com o motivo.
- A pré-visualização mostra o artigo como será publicado e exige login.
- Abrir pela URL o artigo de outro redator em edição responde 403.
- Código perigoso colado no editor, como `<script>`, é removido ao salvar.

**US-006. Revisar e publicar.** Como editor, quero aprovar, devolver ou agendar. *(RF-015, RF-016, RF-018, RF-023, RF-024)*
- Ao devolver, o comentário é obrigatório e fica visível ao redator.
- Um artigo agendado para 8h fica público às 8h de Brasília, sem ação manual.
- Artigo incompleto não é publicado, e a tela lista o que falta.
- Tema sensível sem fonte ou revisor não é publicado.
- Cada mudança de status registra usuário, data e hora.

**US-007. Organizar o blog.** Como editor, quero manter categorias, tags e destaques sem ajuda técnica. *(RF-019, RF-022)*
- Uma nova categoria ativa aparece no menu sem alterar código.
- O sistema impede um terceiro nível de categoria.
- Ao tentar excluir categoria em uso, vejo quantos artigos ela tem.

**US-008. Recomendar um produto.** Como administrador, quero cadastrar um produto uma vez e usá-lo em vários artigos. *(RF-026, RF-027, RF-028, RF-029, RF-030)*
- Trocar o link de afiliado no cadastro atualiza todos os artigos.
- Desativar o produto remove o card de todos os artigos sem quebrar o texto.
- O leitor vê o aviso comercial antes do primeiro produto.
- Só são aceitas URLs `https`.

**US-009. Acompanhar cliques.** Como administrador, quero saber quais produtos e artigos geram cliques. *(RF-031, RF-032)*
- Consigo filtrar por produto, artigo e período, e exportar o resultado em CSV.
- O link leva ao marketplace mesmo que o registro do clique falhe.
- O registro não contém IP, nome ou e-mail.

**US-010. Ser encontrado no Google.** Como responsável, quero que cada conteúdo tenha SEO correto. *(RF-033, RF-034, RF-035, RF-036, RF-037, RF-038)*
- Sem preenchimento manual, título e descrição são gerados do título e do resumo.
- Alterar o slug de um artigo publicado cria um 301 do endereço antigo para o novo.
- O sitemap contém apenas conteúdo público e inclui o artigo novo em até 1 hora.
- Os dados estruturados passam no teste de pesquisa aprimorada do Google sem erros.

**US-011. Acompanhar a operação.** Como administrador, quero uma visão geral e controle de acesso. *(RF-039, RF-040, RF-041, RF-042, RF-043)*
- Os números vêm do banco; sem dados, a tela orienta o próximo passo.
- O menu mostra só o que o perfil pode acessar, e a URL direta também é bloqueada.
- Desativar um usuário encerra o acesso e mantém os artigos.

### V2 e V3

O detalhamento completo será feito antes de cada versão, com o que for aprendido no MVP.

| ID | História | Aceite essencial | Requisitos |
|---|---|---|---|
| US-012 | Como responsável comercial, quero programar banners por campanha | O banner entra e sai no período sem ação manual, e posição vazia não quebra o layout | RF-044 a RF-049 |
| US-013 | Como responsável comercial, quero mostrar resultados ao anunciante | O relatório bate com os eventos registrados e explica o que é impressão e clique | RF-050, RF-051 |
| US-014 | Como leitor, quero saber quando um conteúdo é pago | O rótulo aparece antes do título e nos cards de listagem | RF-052 |
| US-015 | Como leitor, quero comentar um artigo | O comentário só aparece após aprovação, e links nele usam `rel="ugc nofollow"` | RF-053 |
| US-016 | Como leitor, quero assinar e cancelar a newsletter | Só recebe quem confirmou, e o cancelamento não exige login | RF-054, RF-055 |
| US-017 | Como leitor, quero controlar o uso de cookies | Rejeitar é tão fácil quanto aceitar, e a escolha pode ser revista | RF-056, RF-057, RF-058 |
| US-018 | Como editor, quero recuperar uma versão anterior do texto | A restauração cria uma nova versão e não apaga o histórico | RF-025 |

## 8. Requisitos não funcionais

As metas abaixo são propostas deste PRD, exceto as de Core Web Vitals, que são os limites publicados pelo Google. RNF-002, RNF-013, RNF-014 e a parte de produção de RNF-010 e RNF-016 são verificados na etapa E6; os demais, até a E5.

| ID | Tema | Meta verificável |
|---|---|---|
| RNF-001 | Core Web Vitals | LCP até 2,5 s, INP até 200 ms e CLS até 0,1 no percentil 75, em celular e desktop. Antes de haver tráfego, a verificação é por Lighthouse móvel, com desempenho de pelo menos 90 |
| RNF-002 | Servidor | 95% das páginas públicas respondem em até 500 ms com 1.000 artigos cadastrados |
| RNF-003 | Consultas | O número de consultas por listagem é constante, sem crescer com os itens, e isso é coberto por teste |
| RNF-004 | Imagens | Upload em JPEG, PNG ou WebP até 5 MB; entrega em WebP com `srcset`, dimensões declaradas e lazy loading fora da primeira tela |
| RNF-005 | Responsividade | Sem falhas em 360, 768, 1024 e 1440 px, nas duas versões mais recentes de Chrome, Edge, Firefox e Safari |
| RNF-006 | Acessibilidade | WCAG 2.2 nível AA nos modelos de página; nenhum erro crítico em ferramenta automática; fluxos principais completos só com teclado |
| RNF-007 | Acesso | Bloqueio temporário após 5 tentativas de login em 15 minutos; senhas com os validadores do Django; permissão verificada no servidor em cada ação |
| RNF-008 | Proteção web | CSRF, saneamento de HTML por lista de permissões, CSP, HSTS e proteção contra clickjacking; `check --deploy` sem alertas não justificados |
| RNF-009 | Uploads | Tipo verificado pelo conteúdo do arquivo; imagem regravada; metadados de localização removidos; nome gerado pelo sistema |
| RNF-010 | Segredos | Somente em variáveis de ambiente; `DEBUG` desligado em produção; a partir da E6, PostgreSQL sem porta pública |
| RNF-011 | Antispam | Campo oculto e limite de 5 envios por hora por origem nos formulários públicos |
| RNF-012 | LGPD | Inventário de dados, finalidade e retenção; canal para titulares; expurgo automático conforme RN-027 |
| RNF-013 | Backup | Banco e mídia copiados diariamente para fora do servidor, por 14 dias; perda máxima de 24 h; restauração em até 4 h, testada antes do lançamento e a cada trimestre |
| RNF-014 | Disponibilidade | 99,5% ao mês, com verificação de saúde e alerta externo |
| RNF-015 | Qualidade | Cobertura mínima de 80% nas regras de negócio e de 100% das transições de status e permissões; testes e lint a cada envio de código |
| RNF-016 | Operação | Na E0, o projeto roda com ambiente virtual do Python e `manage.py`, seguindo só o README. Na E6, sobe com um comando do Docker Compose, com documentação de implantação, reversão e restauração |
| RNF-017 | Logs | Erros e ações administrativas registrados sem senhas, tokens ou dados pessoais desnecessários |

## 9. Navegação, URLs e interface

### URLs

| Página | URL |
|---|---|
| Início | `/` |
| Categoria | `/categorias/caes/` |
| Subcategoria | `/categorias/caes/racas/` |
| Tag | `/tags/filhotes/` |
| Artigo | `/artigos/como-escolher-racao/` |
| Autor | `/autores/nome-do-autor/` |
| Busca | `/busca/?q=termo` |
| Institucionais | `/sobre/`, `/contato/`, `/anuncie/`, `/privacidade/`, `/cookies/`, `/termos/` |
| Painel | `/painel/` |

A URL do artigo não inclui a categoria, portanto mudar um artigo de categoria não altera o endereço. Cada página de uma listagem paginada tem URL própria e canônica para si mesma.

### Interface

- **Tom visual:** confiança, acolhimento, natureza e cuidado, com aparência editorial limpa e destaque para fotografias.
- **Base:** mobile-first com Bootstrap 5; cores, tipografia e espaçamentos definidos como variáveis em um só lugar, a partir do Design System.
- **Design System e logomarca:** a fonte oficial é a pasta `C:\Sources\Projects\Mundodosanimais\design_system`. Nenhuma tela define cor, fonte ou logomarca que não esteja nela. Os arquivos usados pelo site são copiados para `app/static/`, e a pasta continua sendo a referência em caso de diferença.
- **Cabeçalho:** marca, categorias, busca. **Rodapé:** institucionais, redes sociais e aviso sobre links comerciais.
- **Artigo:** coluna de leitura de até cerca de 70 caracteres por linha e corpo de pelo menos 16 px.
- **Componentes reutilizáveis:** card de artigo, card de produto, paginação, trilha, alerta, campo de formulário, estado vazio e, na V2, espaço publicitário.
- **Comercial:** cards de produto e anúncios têm aparência distinta do conteúdo e distância que evite clique acidental.
- **Estados previstos em toda tela:** carregando, vazio, erro e sucesso.

### Padrão editorial

- Título fiel ao conteúdo, introdução direta, parágrafos curtos e subtítulos descritivos.
- Imagens próprias ou com licença registrada.
- Nada de promessa de cura, diagnóstico ou dosagem sem fonte e revisão humana. Texto gerado com IA segue a mesma regra.
- Links internos para artigos relacionados sempre que ajudarem o leitor.

## 10. Arquitetura

Aplicação Django única e modular, com páginas renderizadas no servidor.

O projeto tem dois momentos, por decisão de Geovani (D-20). Primeiro, toda a aplicação é desenvolvida e testada no computador, com SQLite e sem Docker. Depois, na etapa E6, ela passa para PostgreSQL, entra em containers e vai para a VPS.

**Desenvolvimento, da E0 à E5**

```mermaid
flowchart LR
    V1[Navegador] --> R[Django com runserver]
    R --> S[(SQLite: db.sqlite3)]
    R --> M[Pasta media]
    R --> C[E-mail exibido no terminal]
```

**Produção, a partir da E6**

```mermaid
flowchart LR
    V[Navegador] -->|HTTPS| N[Nginx]
    N -->|estáticos e mídia| F[(Volumes de arquivos)]
    N --> D[Django + Gunicorn]
    D --> P[(PostgreSQL)]
    D --> F
    D --> E[Serviço de e-mail]
    P --> B[Backup externo diário]
    F --> B
```

### Tecnologias

| Camada | Escolha | Motivo |
|---|---|---|
| Linguagem | Python 3.13 | Compatível com o Django 5.2 |
| Framework | Django 5.2 LTS | Suporte até abril de 2028. A migração para a 6.2 LTS, prevista para abril de 2027, pode ser feita com calma |
| Banco, da E0 à E5 | SQLite, padrão do Django | Não exige instalação nem configuração |
| Banco, a partir da E6 | PostgreSQL 18 | Suporte até novembro de 2030. A 19 saiu em novembro de 2026 e ainda é muito recente |
| Busca | Texto normalizado, sem acentos e em minúsculas, gravado com o artigo | Funciona igual no SQLite e no PostgreSQL. A busca textual do PostgreSQL pode ser avaliada na E6 |
| Interface | Templates Django, Bootstrap 5.3 e JavaScript pontual | Páginas leves e indexáveis |
| Execução, da E0 à E5 | Ambiente virtual do Python e `runserver` | Foco no desenvolvimento da aplicação (D-20) |
| Execução, a partir da E6 | Docker Compose, Gunicorn e Nginx em VPS Linux | Confirmado por Geovani (D-07) |
| Cache | Cache do Django com tabela no próprio banco | Redis só entra com necessidade medida |

### Organização do projeto

O blog segue a organização do projeto `sge`, por decisão de Geovani (D-19):

- A pasta `app/` é o projeto Django: guarda configuração, rotas principais, tela inicial, indicadores e templates compartilhados.
- Cada assunto do domínio é um app próprio na raiz, com nome em inglês, no plural quando representa um cadastro.
- Cada app contém os próprios modelos, formulários, rotas, views e templates.
- A pasta `services/` reúne a comunicação com serviços externos.

```text
Mundodosanimais/                 # C:\Sources\Projects\Mundodosanimais
├── app/                         # projeto Django
│   ├── __init__.py
│   ├── asgi.py
│   ├── wsgi.py
│   ├── settings.py              # único, lê variáveis de ambiente
│   ├── urls.py                  # rotas principais; inclui as de cada app
│   ├── views.py                 # página inicial do blog e do painel
│   ├── metrics.py               # indicadores da tela inicial do painel
│   ├── sitemaps.py
│   ├── tests.py                 # testes que envolvem vários apps
│   ├── static/                  # CSS, JavaScript e imagens do layout
│   └── templates/
│       ├── base.html            # layout público
│       ├── base_panel.html      # layout do painel
│       ├── home.html            # início do blog
│       ├── panel_home.html      # início do painel
│       ├── 404.html
│       ├── 500.html
│       ├── components/          # _header, _footer, _sidebar, _pagination...
│       └── registration/        # login e recuperação de senha
├── analytics/
├── articles/
├── authentication/
├── authors/
├── categories/
├── contacts/
├── images/
├── marketplaces/
├── pages/
├── products/
├── tags/
├── services/                    # integrações externas
│   ├── __init__.py
│   └── notify.py                # aviso por e-mail
├── contexto/                    # documentos de origem
├── design_system/               # Design System e logomarca
├── docs/                        # decisões (adr/) e operação
├── media/                       # imagens enviadas, fora do Git
├── .env.example
├── .flake8
├── .gitignore
├── db.sqlite3                   # banco de desenvolvimento, fora do Git
├── manage.py
├── PRD_Mundo_dos_Animais.md
├── README.md
├── requirements.txt
└── requirements_dev.txt
```

**Criados somente na etapa E6**, também na raiz: `Dockerfile`, `docker-compose.yml`, `docker-compose.prod.yml`, `.dockerignore`, `cron` e a pasta `nginx/`.

**Dentro de cada app**, tomando `categories` como exemplo:

```text
categories/
├── migrations/
├── templates/
│   ├── category_list.html           # telas do painel
│   ├── category_create.html
│   ├── category_update.html
│   ├── category_detail.html
│   ├── category_delete.html
│   └── category_public_detail.html  # página do blog
├── __init__.py
├── admin.py
├── apps.py
├── forms.py
├── models.py
├── tests.py
├── urls.py
└── views.py
```

Arquivos sem uso não são criados. `signals.py` e `management/commands/` aparecem só nos apps que precisarem deles.

### Apps

| App | Responsabilidade | Modelos | Versão |
|---|---|---|---|
| `authentication` | Usuário próprio, acesso, grupos e permissões | `User` | MVP |
| `categories` | Categorias e subcategorias | `Category` | MVP |
| `tags` | Tags | `Tag` | MVP |
| `authors` | Autores e página pública do autor | `Author` | MVP |
| `images` | Biblioteca de imagens | `MediaImage` | MVP |
| `articles` | Artigos, fluxo editorial, busca e produtos no texto | `Article`, `ArticleSource`, `ArticleEvent`, `ArticleProduct` | MVP |
| `marketplaces` | Marketplaces de destino dos links | `Marketplace` | MVP |
| `products` | Produtos divulgados nos artigos | `Product` | MVP |
| `analytics` | Visualizações, cliques e relatórios | `ProductClick`, `ArticleViewDaily` | MVP |
| `pages` | Páginas institucionais, configurações do site e redirecionamentos | `Page`, `SiteSetting`, `Redirect` | MVP |
| `contacts` | Formulário e mensagens de contato | `ContactMessage` | MVP |
| `advertisers` | Anunciantes e patrocinadores | `Advertiser` | V2 |
| `campaigns` | Campanhas e patrocínios | `Campaign`, `Sponsorship` | V2 |
| `banners` | Posições, banners e seus resultados | `AdPlacement`, `Banner`, `AdClick`, `AdImpressionDaily` | V2 |
| `comments` | Comentários e moderação | `Comment` | V3 |
| `newsletter` | Inscrições; o envio fica em `services/` | `NewsletterSubscriber` | V3 |

`ArticleRevision`, da V3, fica em `articles`. A pasta `app/` não tem modelos.

### O que muda em relação ao sge

O blog herda a organização de pastas, mas não estas configurações, que contrariam requisitos deste PRD:

| Tema | No sge | No blog | Requisito |
|---|---|---|---|
| Senhas e chaves | Dentro de `settings.py` | Em variáveis de ambiente | RNF-010 |
| Modo de depuração | Sempre ligado | Ligado só no ambiente local | RNF-010 |
| Banco | SQLite como padrão | SQLite só no desenvolvimento; PostgreSQL a partir da E6 | D-20 |
| Porta do banco | Publicada pelo Docker | Interna, a partir da E6 | RNF-010 |
| Servidor no contêiner | `runserver` | Gunicorn e Nginx, a partir da E6 | RNF-002 |
| Fuso horário | Sem suporte a fuso | Suporte ligado, exigido pelo agendamento | RF-016 |
| API REST com JWT | Presente em cada app | Ausente, pois a API está fora do escopo | Seção 4 |

### Convenções

- Código, modelos e banco em inglês; interface, URLs e documentação em português.
- Views baseadas em classes, com controle de login e permissão em cada uma.
- As telas do painel usam os nomes `*_list`, `*_create`, `*_update`, `*_detail` e `*_delete`. As páginas do blog levam `_public_` no nome, para não haver conflito entre templates.
- Cada `urls.py` declara as rotas públicas e as do painel, estas sob `/painel/`.
- Regras de negócio nos modelos e validação nos formulários. `signals.py` só para efeitos secundários, como o aviso de contato. Falhas são registradas em log, nunca ignoradas.
- Consultas da tela inicial do painel em `app/metrics.py`, com agregação feita pelo banco.
- O expurgo de dados (RN-027) é um comando do `manage.py`. Na E6, o `cron` passa a executá-lo, junto com o backup (RNF-013). A publicação agendada não depende dele (RN-002).
- Modelo de usuário próprio desde a primeira migração, pois trocá-lo depois é trabalhoso.
- O banco é escolhido por variável de ambiente, com SQLite como padrão. Até a E5, o código usa só recursos do Django que funcionam nos dois bancos, sem SQL próprio de um deles. Isso torna a migração da E6 simples.
- O SQLite não impõe o tamanho máximo dos textos. Por isso, os limites são validados nos formulários e nos modelos.
- Datas gravadas em UTC e exibidas em `America/Sao_Paulo`.
- Cada decisão técnica relevante gera um registro curto em `docs/adr/`.

## 11. Modelo de dados

```mermaid
erDiagram
    USER |o--o| AUTHOR : "pode ter perfil"
    AUTHOR ||--o{ ARTICLE : assina
    CATEGORY |o--o{ CATEGORY : "tem subcategoria"
    CATEGORY ||--o{ ARTICLE : classifica
    ARTICLE }o--o{ TAG : recebe
    MEDIA_IMAGE |o--o{ ARTICLE : ilustra
    ARTICLE ||--o{ ARTICLE_SOURCE : cita
    ARTICLE ||--o{ ARTICLE_EVENT : registra
    ARTICLE ||--o{ ARTICLE_PRODUCT : recomenda
    PRODUCT ||--o{ ARTICLE_PRODUCT : aparece
    MARKETPLACE ||--o{ PRODUCT : vende
    ARTICLE ||--o{ ARTICLE_VIEW_DAILY : acumula
    PRODUCT ||--o{ PRODUCT_CLICK : recebe
    ARTICLE |o--o{ PRODUCT_CLICK : origina
```

### Entidades do MVP

Todas usam chave primária `BigAutoField` e, salvo eventos e totais, têm `created_at` e `updated_at`. O ponto de interrogação indica campo opcional.

| Entidade | Campos principais | Restrições e exclusão |
|---|---|---|
| `User` | email, name, is_active, grupos | E-mail único e usado como login. Desativar em vez de excluir |
| `Author` | user?, name, slug, bio, photo?, credentials? | Slug único. Protegido se tiver artigos |
| `Category` | parent?, name, slug, description, order, is_active, seo_title?, seo_description? | Slug único no mesmo nível; máximo de 2 níveis. Protegida se em uso |
| `Tag` | name, slug | Ambos únicos. Excluir remove só o vínculo |
| `MediaImage` | file, alt_text, caption?, credit?, license?, width, height, uploaded_by | Protegida se em uso |
| `Article` | title, slug, summary, body, cover?, author, created_by, category, tags, status, publish_at?, content_updated_at?, is_featured, featured_order?, is_sensitive, reviewer_name?, reviewer_credentials?, related, replacement?, search_title, search_text, seo_title?, seo_description? | Slug único. Agendado ou publicado exige `publish_at`. Índices em (status, publish_at) e em (category, publish_at). Os campos de busca são preenchidos pelo sistema |
| `ArticleSource` | article, title, url?, publisher?, accessed_at? | Excluída com o artigo |
| `ArticleEvent` | article, user, from_status?, to_status?, old_slug?, new_slug?, comment?, created_at | Apenas inclusão |
| `Marketplace` | name, slug, link_mode (direto ou redirecionamento), allows_price, disclosure_text?, is_active | Protegida se tiver produtos |
| `Product` | marketplace, category?, name, slug, description, image?, product_url, affiliate_url, button_label, price?, currency?, price_checked_at?, notes?, is_active | Slug único. Preço exige moeda e data. Desativar em vez de excluir |
| `ArticleProduct` | article, product, position, placement (texto ou final) | Par artigo e produto único |
| `ProductClick` | product, article?, clicked_at | Índices em (product, clicked_at) e (article, clicked_at) |
| `ArticleViewDaily` | article, date, count | Par artigo e data único |
| `Page` | title, slug, body, seo_title?, seo_description?, is_published | Slug único |
| `Redirect` | old_path, new_path | `old_path` único |
| `ContactMessage` | name, email, subject?, message, status, created_at | Expurgo conforme RN-027 |
| `SiteSetting` | nome, logotipo, redes, e-mail e textos de aviso | Registro único |

**Produto dentro do texto.** O editor grava uma marcação como `[[produto:slug]]`, e a página a troca pelo card ao ser exibida. `ArticleProduct` é sincronizado ao salvar, para que relatórios saibam onde cada produto aparece.

### Entidades posteriores

- **V2:** `Advertiser` (com indicação de patrocinador, sem uma tabela `Sponsor` separada), `Campaign`, `AdPlacement`, `Banner`, `Sponsorship`, `AdClick` e `AdImpressionDaily`. Impressões são somadas por dia para evitar o crescimento rápido da tabela.
- **V3:** `Comment`, `NewsletterSubscriber`, `ArticleRevision`.

## 12. Plano de entregas

Cada etapa termina com testes passando, documentação atualizada e demonstração. Não há prazos aqui porque dependem de quantas pessoas e horas estarão disponíveis.

### MVP

| Etapa | Entrega | Requisitos | Pronto quando |
|---|---|---|---|
| **E0. Fundação** | Repositório com a pasta `app/`, ambiente virtual, SQLite, configuração por variáveis de ambiente, usuário próprio, grupos, layout base, testes automáticos | RF-012, RF-039, RF-042, RF-043 | Uma máquina nova roda o projeto seguindo só o README, sem Docker, e cada perfil vê o menu correto |
| **E1. Núcleo editorial** | Categorias, tags, autores, imagens, artigos e fluxo de revisão | RF-013 a RF-024, RF-033 | Um artigo vai de rascunho a agendado só pelo painel, e todas as transições e permissões estão testadas |
| **E2. Portal público** | Início, listagens, artigo, busca, institucionais, contato e erros | RF-001 a RF-011, RF-041 | As histórias US-001 a US-004 passam no celular e no desktop |
| **E3. SEO** | Metadados, sitemap, robots, dados estruturados e redirecionamentos | RF-034 a RF-038 | US-010 aceita |
| **E4. Links de produtos** | Marketplaces, produtos, cards, avisos, cliques, relatório e tela inicial do painel | RF-026 a RF-032, RF-040 | US-008, US-009 e US-011 aceitas |
| **E5. Homologação local** | Revisão completa da aplicação no computador: segurança, acessibilidade, desempenho e textos | RNF-001 (Lighthouse), RNF-003 a RNF-009, RNF-011, RNF-012, RNF-015, RNF-017 | Todas as histórias do MVP aceitas por Geovani, com testes e lint passando em SQLite |
| **E6. Containers e publicação** | Migração para PostgreSQL, Docker, VPS, HTTPS, backup e monitoramento | RNF-001, RNF-002, RNF-010, RNF-013, RNF-014, RNF-016 | Roteiro da E6 e lista de lançamento completos |

As etapas E3 e E4 podem trocar de ordem. Se for preciso lançar antes, a E4 é a melhor candidata a adiamento, porque o blog funciona sem ela.

**Situação das etapas**

- [X] E0. Fundação
- [X] E1. Núcleo editorial
- [X] E2. Portal público
- [X] E3. SEO
- [X] E4. Links de produtos
- [ ] E5. Homologação local
- [ ] E6. Containers e publicação

### Etapa E6: PostgreSQL, Docker e VPS

**Situação:** adiada. **Quando executar:** somente depois da E5 aprovada e a pedido de Geovani. Até lá, nenhum arquivo de Docker é criado.

**Parte 1. Migração do SQLite para o PostgreSQL**

- [ ] Fazer uma cópia do `db.sqlite3` e da pasta `media/`
- [ ] Subir o PostgreSQL 18 em um container, com volume persistente
- [ ] Criar as tabelas com as migrações do Django e rodar todos os testes no PostgreSQL
- [ ] Transferir os dados reais e descartar os de exemplo
- [ ] Conferir a quantidade de registros por tabela, os acentos, as datas, as imagens e o login
- [ ] Conferir a busca e decidir se vale usar a busca textual do PostgreSQL

**Parte 2. Containers**

- [ ] Criar `Dockerfile`, `.dockerignore`, `docker-compose.yml` e `docker-compose.prod.yml`
- [ ] Configurar Gunicorn, Nginx, arquivos estáticos, mídia, verificação de saúde e `cron`
- [ ] Manter segredos em variáveis de ambiente, `DEBUG` desligado e PostgreSQL sem porta pública
- [ ] Subir tudo no computador com um comando e repetir a homologação
- [ ] Confirmar que os dados sobrevivem à recriação dos containers

**Parte 3. Publicação na VPS**

- [ ] Preparar a VPS, com firewall, Docker e Docker Compose
- [ ] Apontar `mundodosanimais.blog` para a VPS e ativar HTTPS
- [ ] Implantar, configurar o serviço de e-mail e o monitoramento
- [ ] Ativar o backup diário externo

**Lista de lançamento**

- [ ] Todas as histórias do MVP aceitas
- [ ] Restauração de backup testada em ambiente limpo
- [ ] Privacidade, Cookies e Termos publicados e conferidos por Geovani (sem revisão jurídica no início, D-08)
- [ ] `https://mundodosanimais.blog` no ar, com `www` redirecionando para ele, e e-mail funcionando
- [ ] Sitemap enviado ao Search Console
- [ ] Artigos iniciais revisados em todas as categorias visíveis (sugestão: ao menos 3 em cada)
- [ ] Procedimento de reversão testado

### V2 e V3

| Versão | Depende de | Pronta quando | Fica para depois |
|---|---|---|---|
| **V2. Publicidade** (RF-044 a RF-052) | MVP estável e tráfego que interesse a anunciantes | US-012 a US-014 aceitas, sem piorar os Core Web Vitals | Leilão, segmentação e portal do anunciante |
| **V3. Relacionamento** (RF-025, RF-053 a RF-058) | Pessoa para moderar, provedor de e-mail escolhido, textos legais atualizados | US-015 a US-018 aceitas e nenhum rastreador antes do consentimento | Recomendação personalizada e aplicativo |

### Estratégia de testes

| Tipo | Cobertura principal |
|---|---|
| Unitário | Transições de status, visibilidade, slugs, validações, regras de preço e contagem |
| Integração | Páginas, permissões por perfil, busca, paginação, uploads, sitemap e cliques |
| Segurança | HTML malicioso, arquivo disfarçado, acesso direto por URL e limite de tentativas |
| Manual por etapa | Tamanhos de tela, teclado, leitor de tela e Lighthouse |

Testes de ponta a ponta automatizados ficam para quando o número de fluxos justificar.

## 13. Riscos

| ID | Risco | Impacto | Resposta |
|---|---|:---:|---|
| R-01 | Orientação errada sobre saúde animal prejudicar um animal ou a credibilidade | Alto | RF-023 e RN-006 |
| R-02 | Escopo grande atrasar o lançamento | Alto | Seguir as etapas; publicidade e comentários só depois do MVP |
| R-03 | Descumprir as regras de um marketplace e perder comissão ou conta | Alto | Regras por marketplace (RN-018, RN-019) e leitura do contrato antes de cadastrar produtos |
| R-04 | Pouco conteúdo no lançamento | Alto | Produzir artigos em paralelo ao desenvolvimento |
| R-05 | Uso de imagem sem licença | Médio | Crédito e licença na biblioteca |
| R-06 | Falha de privacidade ou LGPD, sem revisão jurídica no início | Alto | Risco aceito no lançamento, com coleta mínima, retenção definida e nenhum rastreador não essencial. Reavaliar antes da newsletter, dos comentários e do GA4 |
| R-07 | Perda de dados no servidor | Alto | RNF-013 |
| R-08 | Spam no contato e, na V3, nos comentários | Médio | RNF-011 e moderação prévia |
| R-09 | Anúncios prejudicarem leitura e desempenho | Médio | Limite de posições e acompanhamento do RNF-001 |
| R-10 | Artigo tratar de diagnóstico, tratamento ou medicação além da competência do revisor, que é técnico | Alto | Página informa a qualificação real do revisor. Recomendação deste PRD: evitar esses temas ou submetê-los também a um médico-veterinário, a quem a [Lei 5.517/1968, art. 5º](https://www.planalto.gov.br/ccivil_03/leis/l5517.htm) reserva a prática clínica |
| R-11 | Diferenças entre SQLite e PostgreSQL aparecerem só no fim | Médio | Código compatível com os dois bancos (seção 10) e todos os testes repetidos no PostgreSQL na E6, antes da publicação |

**Atenção se um dos marketplaces for a Amazon (R-03).** As políticas consultadas, na versão do Canadá, condicionam a exibição de preços a dados fornecidos pela própria Amazon, excluem de comissão compras feitas por certos links de redirecionamento e restringem links que escondam o destino. Por isso o padrão deste PRD é link direto e sem preço. Confirme no contrato do programa brasileiro antes de cadastrar produtos.

## 14. Decisões

### 14.1 Para você confirmar

Todas as perguntas numeradas foram respondidas. Falta escolher o serviço de e-mail do aviso de contato e a frequência de publicação, ambos até a E6.

**Já confirmado por Geovani**

| ID | Decisão | Efeito | Data |
|---|---|---|---|
| D-01 | No início, só Geovani publica | Uma única conta de Administrador, que publica direto do rascunho (RN-004). Os perfis Redator e Editor continuam previstos para uma equipe futura | 25/12/2026 |
| D-02 | O blog não terá afiliados. Os artigos poderão ter links de produtos que Geovani divulga como afiliado de marketplaces | Cadastro manual de produtos e marketplaces, na etapa E4 | 28/12/2026 |
| D-03 | Não haverá programa de afiliados no blog | Fora do escopo das três versões | 28/12/2026 |
| D-04 | Comentários e newsletter ficam para a V3 | Fora do MVP e da V2, conforme a seção 4 | 28/12/2026 |
| D-05 | O Design System e a logomarca ficam em `C:\Sources\Projects\Mundodosanimais\design_system`, em um arquivo chamado "design-system.html" e "logomarca.png" respectivamente | A pasta é a fonte oficial da identidade visual e será aplicada até a etapa E2. Em 29/12/2026 os dois arquivos já estavam nela | 28/12/2026 |
| D-06 | O domínio é `mundodosanimais.blog` | Usado nas URLs canônicas, no sitemap, no certificado e nas configurações de produção | 28/12/2026 |
| D-07 | Hospedagem em VPS Linux com Docker e Docker Compose | Implantação na etapa E6 | 28/12/2026 |
| D-08 | A revisão veterinária será do Técnico Veterinário Ricardo Cardoso. Não haverá revisão jurídica no início | Ricardo é o revisor dos artigos sensíveis (RN-006) e não precisa de conta no painel. O risco jurídico está em R-06 | 28/12/2026 |
| D-19 | A organização de pastas segue a do projeto `sge` | Configuração em `app/` e um app por assunto na raiz, no lugar dos apps `core`, `accounts` e `blog` sugeridos nos documentos de origem | 28/12/2026 |
| D-20 | Desenvolver primeiro com SQLite e sem Docker. PostgreSQL, containers e VPS vêm depois da aplicação pronta e testada | Etapas E0 a E5 no computador e nova etapa E6, executada a pedido de Geovani | 29/12/2026 |

### 14.2 Diferenças entre os documentos de origem

| ID | Tema | Visão | Prompt Mestre | Adotado |
|---|---|---|---|---|
| D-09 | Ordem das entregas | Comentários e newsletter antes da monetização | Links de produtos no MVP; comentários e newsletter por último | Prompt Mestre, por ter o MVP mais detalhado e menos moderação no início |
| D-10 | Perfis | Autor e Moderador | Redator e Responsável comercial | União dos dois; Autor e Redator são o mesmo perfil |
| D-11 | Status | Quatro estados, com arquivamento citado à parte | Cinco estados, incluindo arquivado | Cinco estados |
| D-12 | Termos de Uso | Previstos | Não citados | Incluídos no MVP |
| D-13 | Categorias por artigo | Várias | Uma | Uma principal, com tags para os cruzamentos |

### 14.3 Escolhas técnicas deste PRD

| ID | Escolha | Alternativa | Por quê |
|---|---|---|---|
| D-14 | Django 5.2 LTS | 6.1, mais nova, com suporte até dezembro de 2027 | Menos atualizações obrigatórias no primeiro ano |
| D-15 | Painel próprio, com Django Admin só para usuários e grupos | Telas próprias para tudo | Evita refazer telas pouco usadas |
| D-16 | Agendamento por consulta | Fila com Celery e Redis | Menos serviços para operar |
| D-17 | Clique registrado em paralelo ao link direto | Redirecionamento interno para todos os marketplaces | Reduz o risco de descumprir as regras dos marketplaces. Em troca, bloqueadores podem impedir parte dos registros |
| D-18 | Editor de texto a escolher na E1, em um ADR | | É preciso comparar licença, acessibilidade e inserção de produtos |

## 15. Rastreabilidade

| Objetivo | Histórias | Requisitos | Verificação principal |
|---|---|---|---|
| OBJ-1 | US-005, US-006, US-007, US-018 | RF-012 a RF-025 | Testes de transição e permissão |
| OBJ-2 | US-001, US-002, US-003 | RF-001 a RF-007, RF-011 | Testes de listagem e busca; telas em 4 larguras |
| OBJ-3 | US-010 | RF-033 a RF-038 | Testes de metadados e sitemap; teste do Google |
| OBJ-4 | US-004, US-006, US-014, US-015, US-016, US-017 | RF-008 a RF-010, RF-020, RF-023, RF-052 a RF-057 | Testes de bloqueio de publicação e de contato |
| OBJ-5 | US-008, US-009, US-012, US-013 | RF-026 a RF-032, RF-044 a RF-051, RF-058 | Testes de card, aviso, clique e veiculação |
| OBJ-6 | US-011 | RF-039 a RF-043, RNF-001 a RNF-017 | Integração contínua, Lighthouse e restauração testada |

## 16. Próximos passos

1. Refazer a E0 do início, sem Docker e com SQLite, na pasta `C:\Sources\Projects\Mundodosanimais`, onde está este PRD. Os arquivos mantidos da tentativa anterior, como `settings.py`, `README.md` e `requirements.txt`, ainda citam PostgreSQL e Docker e precisam ser ajustados.
2. Aplicar o Design System e a logomarca, já disponíveis em `design_system/`, até a E2.
3. Antes da E1, detalhar o dicionário de dados e os casos de uso do fluxo editorial.
4. Começar a produção dos primeiros artigos em paralelo.
5. Executar a E6 quando a aplicação estiver pronta e Geovani pedir.

O Prompt Mestre também pede casos de uso completos, diagramas de atividades, dicionário de dados, casos de teste numerados e plano de operação. Eles não estão neste PRD e devem ser produzidos por etapa, a partir dos identificadores daqui.

**Definição de pronto de cada requisito:** critérios de aceite atendidos, testes e migrações incluídos, permissões verificadas, tela conferida em celular e teclado, documentação atualizada e nenhum segredo no código.

## 17. Glossário e referências

| Termo | Significado |
|---|---|
| ADR | Registro curto de uma decisão de arquitetura |
| Canônica | URL preferencial de uma página para os buscadores |
| CMS | Sistema de gerenciamento de conteúdo |
| Core Web Vitals | Métricas de carregamento (LCP), resposta (INP) e estabilidade visual (CLS) |
| CSP e HSTS | Cabeçalhos que restringem a origem dos scripts e obrigam o uso de HTTPS |
| Link de afiliado | Link que identifica Geovani como divulgador e pode gerar comissão paga pelo marketplace |
| LGPD | Lei Geral de Proteção de Dados Pessoais |
| LTS | Versão com suporte de longo prazo |
| MVP | Primeira versão publicável |
| Slug | Parte legível da URL que identifica um conteúdo |

**Fontes externas consultadas em 25 e 28/12/2026**

- [Versões e suporte do Django](https://www.djangoproject.com/download/)
- [Versões e suporte do PostgreSQL](https://www.postgresql.org/support/versioning)
- [Core Web Vitals](https://web.dev/vitals/)
- [Google: qualificação de links externos](https://developers.google.com/search/docs/crawling-indexing/qualify-outbound-links?hl=pt-br)
- [Políticas do programa Amazon Associates, versão do Canadá](https://associates.amazon.ca/help/operating/policies)
