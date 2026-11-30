// Picks the language and applies it to the page. See docs/03_design.md.
(function () {
  'use strict';

  const LANGS = ['kk', 'ru', 'en'];
  const buttons = document.querySelectorAll('[data-lang]');
  let current = 'en';

  // Storage can be blocked, so every access is guarded.
  function readStored() {
    try { return localStorage.getItem('lang'); } catch (e) { return null; }
  }

  function store(lang) {
    try { localStorage.setItem('lang', lang); } catch (e) { /* the URL still carries it */ }
  }

  // Order: ?lang= in the URL, stored choice, browser language, English.
  function pick() {
    const fromUrl = new URLSearchParams(location.search).get('lang');
    const fromBrowser = (navigator.language || '').slice(0, 2).toLowerCase();
    return [fromUrl, readStored(), fromBrowser].find((lang) => LANGS.includes(lang)) || 'en';
  }

  function t(key) {
    return window.STRINGS[current][key];
  }

  function translateElements() {
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const text = t(el.dataset.i18n);
      if (text !== undefined) el.textContent = text;
    });

    // Format: data-i18n-attr="placeholder:key;aria-label:key2"
    document.querySelectorAll('[data-i18n-attr]').forEach((el) => {
      el.dataset.i18nAttr.split(';').forEach((pair) => {
        const [attr, key] = pair.split(':').map((part) => part.trim());
        const value = t(key);
        if (value === undefined) return;
        // A translated link is only set when it is a real HTTPS address.
        if (attr === 'href' && !value.startsWith('https://')) return;
        el.setAttribute(attr, value);
      });
    });
  }

  // Adds ?lang=xx to links that point to our own pages.
  function updateLinks() {
    document.querySelectorAll('a[href]').forEach((link) => {
      const href = link.getAttribute('href');
      if (/^([a-z]+:|\/\/|#)/i.test(href)) return;
      const [beforeHash, hash] = href.split('#');
      const [path, query] = beforeHash.split('?');
      if (!path.endsWith('.html')) return;
      const params = new URLSearchParams(query);
      params.set('lang', current);
      link.setAttribute('href', path + '?' + params + (hash ? '#' + hash : ''));
    });
  }

  function updateAddressBar() {
    const url = new URL(location.href);
    url.searchParams.set('lang', current);
    try { history.replaceState(null, '', url.href); } catch (e) { /* not allowed everywhere */ }
  }

  // Only a click on a language button is remembered (review F-08); links carry ?lang= anyway.
  function apply(lang, remember) {
    current = lang;
    if (remember) store(lang);
    translateElements();

    const page = document.body.dataset.page;
    document.documentElement.lang = lang;
    document.title = t('page.' + page + '.title');
    document.querySelector('meta[name="description"]').content = t('page.' + page + '.description');

    buttons.forEach((button) => {
      button.setAttribute('aria-pressed', String(button.dataset.lang === lang));
    });

    updateLinks();
    updateAddressBar();
    document.dispatchEvent(new CustomEvent('i18n:change'));
  }

  buttons.forEach((button) => {
    button.addEventListener('click', () => apply(button.dataset.lang, true));
  });

  // Back/forward cache restores the old page without running scripts again (review F-02).
  window.addEventListener('pageshow', (event) => {
    const stored = readStored();
    if (event.persisted && LANGS.includes(stored) && stored !== current) apply(stored);
  });

  window.I18N = { t };
  apply(pick());
})();
