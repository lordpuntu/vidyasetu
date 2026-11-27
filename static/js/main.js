// VidyaSetu – Main JavaScript

document.addEventListener('DOMContentLoaded', function () {

  // ── Auto-dismiss alerts ──────────────────────────────────────
  document.querySelectorAll('.alert').forEach(function (alert) {
    var closeBtn = alert.querySelector('.alert-close');
    if (closeBtn) {
      closeBtn.addEventListener('click', function () {
        alert.style.opacity = '0';
        alert.style.transform = 'translateY(-8px)';
        alert.style.transition = 'all 0.3s ease';
        setTimeout(function () { alert.remove(); }, 300);
      });
    }
    // Auto-dismiss success/info alerts after 5 seconds
    if (alert.classList.contains('alert-success') || alert.classList.contains('alert-info')) {
      setTimeout(function () {
        if (alert.parentNode) {
          alert.style.opacity = '0';
          alert.style.transition = 'opacity 0.5s ease';
          setTimeout(function () { if (alert.parentNode) alert.remove(); }, 500);
        }
      }, 5000);
    }
  });

  // ── Mobile hamburger ─────────────────────────────────────────
  var hamburger = document.querySelector('.vs-hamburger');
  var navLinks  = document.querySelector('.vs-nav-links');
  var navActions = document.querySelector('.vs-nav-actions');
  if (hamburger) {
    hamburger.addEventListener('click', function () {
      hamburger.classList.toggle('open');
      if (navLinks)   navLinks.classList.toggle('open');
      if (navActions) navActions.classList.toggle('open');
    });
  }

  // ── Mobile sidebar toggle ────────────────────────────────────
  var sidebarToggle = document.querySelector('.vs-sidebar-toggle');
  var sidebar = document.querySelector('.vs-sidebar');
  var sidebarOverlay = document.querySelector('.vs-sidebar-overlay');

  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', function () {
      sidebar.classList.toggle('open');
      if (sidebarOverlay) sidebarOverlay.classList.toggle('active');
    });
  }

  if (sidebarOverlay) {
    sidebarOverlay.addEventListener('click', function () {
      sidebar.classList.remove('open');
      sidebarOverlay.classList.remove('active');
    });
  }

  // ── Password visibility toggle ───────────────────────────────
  document.querySelectorAll('.password-toggle').forEach(function (toggle) {
    toggle.addEventListener('click', function () {
      var targetId = toggle.dataset.target;
      var input = document.getElementById(targetId);
      if (!input) return;
      if (input.type === 'password') {
        input.type = 'text';
        toggle.textContent = '🙈';
        toggle.title = 'Hide password';
      } else {
        input.type = 'password';
        toggle.textContent = '👁';
        toggle.title = 'Show password';
      }
    });
  });

  // ── Password strength indicator ──────────────────────────────
  var passwordInputs = document.querySelectorAll('input[name="password"]');
  passwordInputs.forEach(function (input) {
    var indicator = document.getElementById('password-strength');
    if (!indicator) return;
    input.addEventListener('input', function () {
      var val = input.value;
      var score = 0;
      if (val.length >= 8) score++;
      if (/[A-Z]/.test(val)) score++;
      if (/[a-z]/.test(val)) score++;
      if (/\d/.test(val)) score++;
      if (/[^A-Za-z0-9]/.test(val)) score++;
      var labels = ['', 'Very Weak', 'Weak', 'Fair', 'Strong', 'Very Strong'];
      var colors = ['', '#DC2626', '#D97706', '#F59E0B', '#059669', '#047857'];
      indicator.textContent = val ? labels[score] : '';
      indicator.style.color = val ? colors[score] : '';
    });
  });

  // ── Stream visibility (hide/show for class 11-12) ───────────
  var classSelect = document.getElementById('class_id');
  var streamGroup = document.getElementById('stream-group');
  if (classSelect && streamGroup) {
    function toggleStream() {
      var val = classSelect.value;
      if (val === '11' || val === '12') {
        streamGroup.style.display = '';
      } else {
        streamGroup.style.display = 'none';
      }
    }
    toggleStream();
    classSelect.addEventListener('change', toggleStream);
  }

  // ── Active nav link highlight ────────────────────────────────
  var currentPath = window.location.pathname;
  document.querySelectorAll('.vs-nav-links a, .vs-sidebar-nav a').forEach(function (a) {
    if (a.getAttribute('href') && currentPath.startsWith(a.getAttribute('href')) && a.getAttribute('href') !== '/') {
      a.classList.add('active');
    }
  });

  // ── Confirm dangerous actions ────────────────────────────────
  document.querySelectorAll('[data-confirm]').forEach(function (el) {
    el.addEventListener('click', function (e) {
      if (!confirm(el.dataset.confirm)) {
        e.preventDefault();
        return false;
      }
    });
  });

});
