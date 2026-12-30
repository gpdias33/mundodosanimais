# ADR 0012 — Política de conteúdo restritiva, com `nonce`

- **Data:** 30/12/2026
- **Situação:** aceita
- **Requisitos:** RNF-008; RF-014

## Contexto

O blog publica HTML escrito por pessoas e exibe imagens enviadas por elas. O
saneamento por lista de permissões (ADR 0004) já barra o que chega pelo editor, mas
uma falha em qualquer outro ponto — um campo esquecido, uma dependência futura —
viraria execução de script no navegador do leitor. A CSP é a segunda barreira.

## Decisão

Um middleware acrescenta `Content-Security-Policy` a toda resposta, com tudo vindo do
próprio site e três exceções declaradas:

- **fontes do Google**, que o Design System usa;
- **vídeo incorporado** apenas de YouTube e Vimeo, as mesmas fontes que o saneador
  aceita;
- **imagens** do próprio site e `data:`.

Nada de `'unsafe-inline'` nem `'unsafe-eval'`. Os blocos `<script>` da própria página
— hoje só os dados estruturados — usam um `nonce` gerado por requisição.

Como a política recusa o atributo `style=`, as larguras que estavam no HTML viraram
classes (`.field-xs`, `.field-sm`, `.field-md`). A variável `CSP_REPORT_ONLY` liga o
modo de observação quando for preciso ajustar uma integração nova sem bloquear.

Junto vai `Permissions-Policy`, negando câmera, microfone, localização e os demais
recursos que o blog não usa.

## Consequências

- Script de terceiro só entra com mudança explícita na política — inclusive o GA4 da
  V3, que já depende de consentimento (RN-028).
- Um `style=` esquecido em um template quebra visualmente em vez de passar
  despercebido; há teste garantindo que as páginas não têm nenhum.
- O Bootstrap continua funcionando: ele altera estilo por JavaScript, o que a CSP não
  bloqueia.
- Em produção entra também `upgrade-insecure-requests`; no ambiente local ela fica de
  fora, porque não há HTTPS.
- Relatórios de violação (`report-uri`) ficam para a E6, quando houver um endereço
  público para recebê-los.
