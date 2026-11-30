// Validates the contact form and opens the visitor's mail app. The site itself sends nothing.
(function () {
  'use strict';

  const form = document.getElementById('contact-form');
  const status = document.getElementById('form-status');
  const fields = ['name', 'email', 'message'].map((id) => document.getElementById(id));

  function errorKey(field) {
    if (!field.value.trim()) return 'error.' + field.name + '.required';
    if (field.validity.typeMismatch) return 'error.email.invalid';
    return '';
  }

  // Sets the localized message on the field and shows it below. Returns true if valid.
  function validate(field) {
    field.setCustomValidity(''); // clear the old message before reading validity again
    const key = errorKey(field);
    field.setCustomValidity(key ? window.I18N.t(key) : '');
    field.setAttribute('aria-invalid', String(!field.validity.valid));
    document.getElementById(field.id + '-error').textContent = field.validationMessage;
    return field.validity.valid;
  }

  function mailtoLink() {
    const [name, email, message] = fields.map((field) => field.value.trim());
    const to = encodeURIComponent(window.I18N.t('contact.email')).replace('%40', '@');
    const subject = window.I18N.t('mail.subject') + ': ' + name;
    const body = message + '\n\n' + name + ' <' + email + '>';
    return 'mailto:' + to +
      '?subject=' + encodeURIComponent(subject) +
      '&body=' + encodeURIComponent(body.replace(/\r?\n/g, '\r\n'));
  }

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    status.textContent = '';
    const invalid = fields.filter((field) => !validate(field));
    if (invalid.length) {
      invalid[0].focus();
      return;
    }
    status.textContent = window.I18N.t('form.opened');
    window.location.href = mailtoLink();
  });

  fields.forEach((field) => {
    field.addEventListener('input', () => {
      status.textContent = '';
      if (field.getAttribute('aria-invalid') === 'true') validate(field);
    });
  });

  // Keep visible messages in the selected language.
  document.addEventListener('i18n:change', () => {
    fields.filter((field) => field.getAttribute('aria-invalid') === 'true').forEach(validate);
    if (status.textContent) status.textContent = window.I18N.t('form.opened');
  });

  form.noValidate = true; // our messages replace the browser's own pop-ups
  form.querySelector('[type="submit"]').disabled = false;
})();
