/* Copiar o link do artigo (RF-006). Sem bibliotecas e sem scripts de terceiros. */
(function () {
  'use strict';

  document.addEventListener('click', function (event) {
    var button = event.target.closest('[data-copy-link]');
    if (!button) {
      return;
    }

    var box = button.closest('.share');
    var url = (box && box.dataset.shareUrl) || window.location.href;
    var feedback = box && box.querySelector('[data-copy-feedback]');

    function done(message) {
      if (feedback) {
        feedback.textContent = message;
        window.setTimeout(function () {
          feedback.textContent = '';
        }, 4000);
      }
    }

    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(url).then(
        function () {
          done('Link copiado.');
        },
        function () {
          done('Não foi possível copiar. Use o endereço na barra do navegador.');
        }
      );
      return;
    }

    /* Navegador sem área de transferência: seleciona o endereço para copiar à mão. */
    var field = document.createElement('input');
    field.value = url;
    field.setAttribute('readonly', 'readonly');
    field.style.position = 'absolute';
    field.style.left = '-9999px';
    document.body.appendChild(field);
    field.select();
    try {
      document.execCommand('copy');
      done('Link copiado.');
    } catch (error) {
      done('Não foi possível copiar. Use o endereço na barra do navegador.');
    }
    document.body.removeChild(field);
  });
})();
