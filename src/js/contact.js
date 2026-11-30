// Validates the contact form and opens the visitor's mail app. The site itself sends nothing.
(function () {
  'use strict';

  // If strings.js failed to load, i18n.js did not run either: keep Send disabled (review F-13).
  if (!window.I18N) return;

  // Some mail apps (notably on Windows) ignore longer mailto: links; Cyrillic text grows 6x when encoded.
  const MAX_MAILTO = 1800;

  const form = document.getElementById('contact-form');
  const status = document.getElementById('form-status');
  const fields = ['name', 'email', 'message'].map((id) => document.getElementById(id));

  function errorKey(field) {
    if (!field.value.trim()) return 'error.' + field.name + '.required';
    if (field.validity.typeMismatch) return 'error.email.invalid';
    return '';
  }

  function isMarkedInvalid(field) {
    return field.getAttribute('aria-invalid') === 'true';
  }

  // Sets the localized message on the field and shows it below. Returns true if valid.
  function validate(field) {
    const key = errorKey(field);
    field.setCustomValidity(key ? window.I18N.t(key) : '');
    field.setAttribute('aria-invalid', String(!field.validity.valid));
    const box = document.getElementById(field.id + '-error');
    // Rewrite the live region only when the text changes, so screen readers do not repeat it (F-11).
    if (box.textContent !== field.validationMessage) box.textContent = field.validationMessage;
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
    const link = mailtoLink();
    if (link.length > MAX_MAILTO) {
      const message = fields[2];
      message.setCustomValidity(window.I18N.t('error.message.tooLong'));
      message.setAttribute('aria-invalid', 'true');
      document.getElementById('message-error').textContent = message.validationMessage;
      message.focus();
      return;
    }
    status.textContent = window.I18N.t('form.opened');
    window.location.href = link;
  });

  fields.forEach((field) => {
    field.addEventListener('input', () => {
      status.textContent = '';
      if (isMarkedInvalid(field)) validate(field);
    });
  });

  // Keep visible messages in the selected language.
  document.addEventListener('i18n:change', () => {
    fields.filter(isMarkedInvalid).forEach(validate);
    if (status.textContent) status.textContent = window.I18N.t('form.opened');
  });

  form.noValidate = true; // our messages replace the browser's own pop-ups
  form.querySelector('[type="submit"]').disabled = false;
})();
