(() => {
  const form = document.getElementById('login-form');
  const username = document.getElementById('id_username');
  const password = document.getElementById('id_password');
  const toggle = document.getElementById('vk-toggle-password');
  const submit = form?.querySelector('input[type="submit"]');

  if (username) username.setAttribute('autocomplete', 'username');
  if (password) password.setAttribute('autocomplete', 'current-password');
  if (username && window.matchMedia('(max-height: 620px)').matches) {
    username.removeAttribute('autofocus');
    username.blur();
    window.scrollTo(0, 0);
  }

  if (toggle && password) toggle.addEventListener('click', () => {
    const reveal = password.type === 'password';
    password.type = reveal ? 'text' : 'password';
    toggle.textContent = reveal ? 'Hide' : 'Show';
    toggle.setAttribute('aria-label', reveal ? 'Hide password' : 'Show password');
    toggle.setAttribute('aria-pressed', String(reveal));
    password.focus();
  });

  form?.addEventListener('submit', () => {
    if (!submit) return;
    submit.value = 'Signing in…';
    submit.disabled = true;
  });
})();


