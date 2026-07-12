/**
 * Multi-select moderne pour l'équipe projet (Tom Select).
 * Même principe qu'un select continent, mais avec sélection multiple.
 */
(function () {
  const el = document.querySelector('.js-members-select') || document.getElementById('id_members');
  if (!el || typeof TomSelect === 'undefined') return;

  new TomSelect(el, {
    plugins: ['remove_button', 'checkbox_options'],
    maxItems: null,
    create: false,
    persist: false,
    allowEmptyOption: true,
    placeholder: el.dataset.placeholder || 'Choisir les membres de l’équipe…',
    closeAfterSelect: false,
    hideSelected: false,
    searchField: ['text'],
    render: {
      item: function (data, escape) {
        return `<div class="members-chip">${escape(data.text)}</div>`;
      },
      option: function (data, escape) {
        return `<div class="members-option">${escape(data.text)}</div>`;
      },
      no_results: function () {
        return '<div class="no-results">Aucun utilisateur trouvé</div>';
      },
    },
  });
})();
