// Validates the contact form and opens a pre-filled public GitHub issue in a new tab.
// The site itself sends and stores nothing; the visitor decides on GitHub whether to post it.
(function () {
  'use strict';

  // If strings.js failed to load, i18n.js did not run either: keep Send disabled (review F-13).
  if (!window.I18N) return;

  const ISSUES = 'https://github.com/yeraliyeva/tsis01-24B031020/issues/new';
  // Very long URLs can be refused by browsers or GitHub; Cyrillic text grows 6x when encoded.
  const MAX_URL = 4000;

  const form = document.getElementById('contact-form');
  const status = document.getElementById('form-status');
  const fields = ['name', 'message'].map((id) => document.getElementById(id));

  function errorKey(field) {
    return field.value.trim() ? '' : 'error.' + field.name + '.required';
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

  function issueLink() {
    const [name, message] = fields.map((field) => field.value.trim());
    const title = window.I18N.t('issue.title') + ': ' + name;
    return ISSUES + '?title=' + encodeURIComponent(title) +
      '&body=' + encodeURIComponent(message + '\n\n— ' + name);
  }

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    status.textContent = '';
    const invalid = fields.filter((field) => !validate(field));
    if (invalid.length) {
      invalid[0].focus();
      return;
    }
    const link = issueLink();
    if (link.length > MAX_URL) {
      const message = fields[1];
      message.setCustomValidity(window.I18N.t('error.message.tooLong'));
      message.setAttribute('aria-invalid', 'true');
      document.getElementById('message-error').textContent = message.validationMessage;
      message.focus();
      return;
    }
    status.textContent = window.I18N.t('form.opened');
    window.open(link, '_blank', 'noopener');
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
