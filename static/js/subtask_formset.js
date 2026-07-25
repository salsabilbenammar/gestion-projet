(function () {
  const addBtn = document.getElementById('addSubtaskBtn');
  const body = document.getElementById('subtaskFormsetBody');
  const totalFormsInput = document.querySelector('input[name$="-TOTAL_FORMS"]');
  const template = document.getElementById('subtaskEmptyFormTemplate');

  if (!addBtn || !body || !totalFormsInput || !template) return;

  addBtn.addEventListener('click', function () {
    const index = parseInt(totalFormsInput.value, 10);
    const html = template.innerHTML.replace(/__prefix__/g, String(index));
    body.insertAdjacentHTML('beforeend', html);
    totalFormsInput.value = String(index + 1);

    const newRow = body.lastElementChild;
    if (newRow && window.bindTaskDurationRow) {
      window.bindTaskDurationRow(newRow);
    }
  });
})();
