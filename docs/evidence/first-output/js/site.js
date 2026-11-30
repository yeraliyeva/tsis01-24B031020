// Mobile menu, skip link and the reveal animation.
// The current page is marked with aria-current directly in each HTML file.
(function () {
  'use strict';

  // The menu collapses only when this script runs, so links stay usable without it.
  document.documentElement.classList.add('js');

  const button = document.querySelector('[data-testid="menu"]');
  const menu = document.getElementById(button.getAttribute('aria-controls'));

  function setMenu(open) {
    button.setAttribute('aria-expanded', String(open));
    menu.classList.toggle('open', open);
  }

  button.addEventListener('click', () => {
    setMenu(button.getAttribute('aria-expanded') !== 'true');
  });

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && button.getAttribute('aria-expanded') === 'true') {
      setMenu(false);
      button.focus();
    }
  });

  // Handled here because <base href="/"> on 404.html would turn "#main" into a link to Home.
  document.querySelector('.skip-link').addEventListener('click', (event) => {
    event.preventDefault();
    const main = document.getElementById('main');
    main.focus();
    main.scrollIntoView();
  });

  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!reducedMotion && 'IntersectionObserver' in window) {
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('visible');
        observer.unobserve(entry.target);
      });
    });
    document.querySelectorAll('[data-section]').forEach((section) => {
      section.classList.add('reveal');
      observer.observe(section);
    });
  }
})();
