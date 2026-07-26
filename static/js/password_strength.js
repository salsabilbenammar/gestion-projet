(function () {
  const UPPER = 'ABCDEFGHJKLMNPQRSTUVWXYZ';
  const LOWER = 'abcdefghijkmnopqrstuvwxyz';
  const DIGITS = '23456789';
  const SYMBOLS = '!@#$%&*+-=?';

  function pick(chars) {
    const array = new Uint32Array(1);
    crypto.getRandomValues(array);
    return chars[array[0] % chars.length];
  }

  function shuffle(values) {
    const items = values.slice();
    for (let i = items.length - 1; i > 0; i -= 1) {
      const array = new Uint32Array(1);
      crypto.getRandomValues(array);
      const j = array[0] % (i + 1);
      [items[i], items[j]] = [items[j], items[i]];
    }
    return items.join('');
  }

  function generateStrongPassword(length = 16) {
    const required = [pick(UPPER), pick(LOWER), pick(DIGITS), pick(SYMBOLS)];
    const all = UPPER + LOWER + DIGITS + SYMBOLS;
    while (required.length < length) {
      required.push(pick(all));
    }
    return shuffle(required);
  }

  function ruleChecks(password, confirmPassword) {
    return [
      {
        id: 'length',
        label: 'At least 8 characters',
        ok: password.length >= 8,
      },
      {
        id: 'upper',
        label: 'One uppercase letter',
        ok: /[A-Z]/.test(password),
      },
      {
        id: 'lower',
        label: 'One lowercase letter',
        ok: /[a-z]/.test(password),
      },
      {
        id: 'digit',
        label: 'One number',
        ok: /\d/.test(password),
      },
      {
        id: 'symbol',
        label: 'One special character (!@#$%&*+-=? )',
        ok: /[^A-Za-z0-9]/.test(password),
      },
      {
        id: 'match',
        label: 'Passwords match',
        ok: password.length > 0 && password === confirmPassword,
      },
    ];
  }

  function setFieldType(fields, visible) {
    fields.forEach((field) => {
      field.type = visible ? 'text' : 'password';
    });
  }

  function copyText(text, button) {
    if (!text) return;
    navigator.clipboard.writeText(text).then(() => {
      const original = button.textContent;
      button.textContent = 'Copied';
      setTimeout(() => {
        button.textContent = original;
      }, 1500);
    });
  }

  function initPasswordStrength() {
    const password1 = document.getElementById('id_password1');
    const password2 = document.getElementById('id_password2');
    const password1Wrap = document.getElementById('div_id_password1');
    if (!password1 || !password2 || !password1Wrap) return;

    const panel = document.createElement('div');
    panel.className = 'password-strength-panel';
    panel.innerHTML = `
      <div class="password-strength-head">
        <span class="password-strength-title">Strong password</span>
        <div class="password-strength-actions">
          <button type="button" class="btn btn-sm btn-outline-primary js-suggest-password">
            Suggest password
          </button>
          <button type="button" class="btn btn-sm btn-outline-secondary js-copy-password">
            Copy
          </button>
          <button type="button" class="btn btn-sm btn-outline-secondary js-toggle-password">
            Show
          </button>
        </div>
      </div>
      <ul class="password-strength-rules" aria-live="polite"></ul>
    `;
    password1Wrap.insertAdjacentElement('afterend', panel);

    const rulesList = panel.querySelector('.password-strength-rules');
    const suggestBtn = panel.querySelector('.js-suggest-password');
    const copyBtn = panel.querySelector('.js-copy-password');
    const toggleBtn = panel.querySelector('.js-toggle-password');
    const fields = [password1, password2];
    let visible = false;

    function renderRules() {
      const checks = ruleChecks(password1.value, password2.value);
      rulesList.innerHTML = checks
        .map(
          (check) => `
            <li class="password-strength-rule${check.ok ? ' is-valid' : ''}">
              <span class="password-strength-icon" aria-hidden="true">${check.ok ? '✓' : '○'}</span>
              ${check.label}
            </li>
          `
        )
        .join('');
    }

    function applySuggestedPassword() {
      const value = generateStrongPassword();
      password1.value = value;
      password2.value = value;
      password1.dispatchEvent(new Event('input', { bubbles: true }));
      password2.dispatchEvent(new Event('input', { bubbles: true }));
      renderRules();
    }

    suggestBtn.addEventListener('click', applySuggestedPassword);
    copyBtn.addEventListener('click', () => copyText(password1.value, copyBtn));
    toggleBtn.addEventListener('click', () => {
      visible = !visible;
      setFieldType(fields, visible);
      toggleBtn.textContent = visible ? 'Hide' : 'Show';
    });

    password1.addEventListener('input', renderRules);
    password2.addEventListener('input', renderRules);
    renderRules();
  }

  document.addEventListener('DOMContentLoaded', initPasswordStrength);
})();
