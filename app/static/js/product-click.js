/* Aviso de clique em link de produto (RF-031, RN-018).
 *
 * O link leva ao marketplace do jeito normal; este script apenas avisa o servidor em
 * paralelo. Se o aviso falhar, nada muda para quem está lendo.
 */
(function () {
  'use strict';

  function token() {
    var field = document.querySelector('#clique-produto [name="csrfmiddlewaretoken"]');
    return field ? field.value : '';
  }

  document.addEventListener('click', function (event) {
    var link = event.target.closest('[data-product-click]');
    if (!link) {
      return;
    }

    var data = new FormData();
    data.append('produto', link.dataset.productClick);
    data.append('artigo', link.dataset.article || '');
    data.append('csrfmiddlewaretoken', token());

    try {
      /* `keepalive` mantém o envio mesmo com a página saindo para o marketplace. */
      fetch('/cliques/', { method: 'POST', body: data, keepalive: true }).catch(
        function () {}
      );
    } catch (error) {
      /* Navegador sem fetch: o clique não é contado, e o leitor segue normalmente. */
    }
  });
})();
