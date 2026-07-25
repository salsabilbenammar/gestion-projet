(function () {
  function daysBetween(startValue, endValue) {
    if (!startValue || !endValue) return '';
    const start = new Date(startValue + 'T00:00:00');
    const end = new Date(endValue + 'T00:00:00');
    if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime()) || end < start) {
      return '';
    }
    const diffMs = end.getTime() - start.getTime();
    return String(Math.floor(diffMs / (1000 * 60 * 60 * 24)) + 1);
  }

  function updateDurationForRow(row) {
    const startInput = row.querySelector('input[name*="start_date"]');
    const endInput = row.querySelector('input[name*="end_date"]');
    const display = row.querySelector('.js-duration-display');
    if (!display) return;

    const days = daysBetween(startInput && startInput.value, endInput && endInput.value);
    display.value = days;
    display.placeholder = days ? '' : 'Auto-calculated';
  }

  function bindRow(row) {
    row.querySelectorAll('input[type="date"]').forEach(function (input) {
      input.addEventListener('change', function () {
        updateDurationForRow(row);
      });
      input.addEventListener('input', function () {
        updateDurationForRow(row);
      });
    });
    updateDurationForRow(row);
  }

  window.bindTaskDurationRow = bindRow;

  document.querySelectorAll('.subtask-row, #taskForm').forEach(function (container) {
    bindRow(container);
  });
})();
