// Vish Tech Solutions — shared website behaviour

document.addEventListener('DOMContentLoaded', function () {
  var toggle = document.querySelector('.nav-toggle');
  var links = document.querySelector('.nav-links');

  function closeMenu(returnFocus) {
    if (!toggle || !links) return;
    links.classList.remove('open');
    toggle.setAttribute('aria-expanded', 'false');
    toggle.setAttribute('aria-label', 'Open menu');
    document.body.classList.remove('menu-open');
    if (returnFocus) toggle.focus();
  }

  if (toggle && links) {
    toggle.addEventListener('click', function () {
      var isOpen = links.classList.toggle('open');
      toggle.setAttribute('aria-expanded', String(isOpen));
      toggle.setAttribute('aria-label', isOpen ? 'Close menu' : 'Open menu');
      document.body.classList.toggle('menu-open', isOpen);
      if (isOpen) links.querySelector('a').focus();
    });
    links.querySelectorAll('a').forEach(function (link) {
      link.addEventListener('click', function () { closeMenu(false); });
    });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && links.classList.contains('open')) closeMenu(true);
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 820) closeMenu(false);
    });
  }

  var here = location.pathname.split('/').pop() || 'index.html';
  document.querySelectorAll('.nav-links a').forEach(function (link) {
    if (link.getAttribute('href') === here) {
      link.classList.add('active');
      link.setAttribute('aria-current', 'page');
    }
  });

  var form = document.getElementById('enquiry-form');
  if (form) {
    form.addEventListener('submit', function (event) {
      event.preventDefault();
      var status = document.getElementById('form-status');
      var button = form.querySelector('button[type="submit"]');
      var data = new FormData(form);
      if (data.get('company-website')) return;

      button.disabled = true;
      button.textContent = 'Sending…';

      fetch('/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
        body: new URLSearchParams(data).toString()
      })
        .then(function (response) {
          if (!response.ok) throw new Error('Request failed');
          status.textContent = 'Thank you — your enquiry has been sent. We will respond within one business day.';
          status.className = 'form-status show ok';
          form.reset();
        })
        .catch(function () {
          status.textContent = 'We could not send the form. Please email hr@vishtechsolutions.com or call +27 84 214 3879.';
          status.className = 'form-status show err';
        })
        .finally(function () {
          button.disabled = false;
          button.innerHTML = 'Send enquiry <span aria-hidden="true">→</span>';
        });
    });
  }
});
