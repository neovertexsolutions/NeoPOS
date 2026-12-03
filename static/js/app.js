// ==========================================================================
// SIMPLE POS SYSTEM - CORE JS
// ==========================================================================

function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      if (cookie.substring(0, name.length + 1) === (name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}

const csrfMeta = document.querySelector('meta[name="csrf-token"]');
const csrftoken = csrfMeta?.content || getCookie('sahajpos_csrf_v2');

// Generic Modal Opener
function openModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) {
    modal.classList.add('active');
  }
}

function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) {
    modal.classList.remove('active');
  }
}

// Close modal when clicking on backdrop
document.addEventListener('click', (e) => {
  if (e.target.classList.contains('modal-overlay')) {
    e.target.classList.remove('active');
  }
});

// Auto-dismiss alerts after 5 seconds & Mobile Sidebar Drawer
document.addEventListener('DOMContentLoaded', () => {
  const alerts = document.querySelectorAll('.alert');
  alerts.forEach(alert => {
    setTimeout(() => {
      alert.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
      alert.style.opacity = '0';
      alert.style.transform = 'translateY(-10px)';
      setTimeout(() => alert.remove(), 500);
    }, 5000);
  });

  const sidebar = document.getElementById('appSidebar');
  const backdrop = document.getElementById('sidebarBackdrop');
  const toggleBtn = document.getElementById('sidebarToggle');
  const closeBtn = document.getElementById('sidebarClose');

  if (sidebar && toggleBtn) {
    const setDrawerState = (open) => {
      sidebar.classList.toggle('open', open);
      if (backdrop) {
        backdrop.classList.toggle('active', open);
        backdrop.setAttribute('aria-hidden', open ? 'false' : 'true');
      }
      document.body.classList.toggle('sidebar-open', open);
      toggleBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    };

    toggleBtn.addEventListener('click', (e) => {
      e.stopPropagation();
      setDrawerState(!sidebar.classList.contains('open'));
    });

    if (closeBtn) {
      closeBtn.addEventListener('click', () => setDrawerState(false));
    }

    if (backdrop) {
      backdrop.addEventListener('click', () => setDrawerState(false));
    }

    sidebar.querySelectorAll('.sidebar-nav .nav-item').forEach((link) => {
      link.addEventListener('click', () => {
        if (window.innerWidth <= 1024) {
          setDrawerState(false);
        }
      });
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && sidebar.classList.contains('open')) {
        setDrawerState(false);
      }
    });

    window.addEventListener('resize', () => {
      if (window.innerWidth > 1024 && sidebar.classList.contains('open')) {
        setDrawerState(false);
      }
    });
  }
});
