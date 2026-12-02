
    (function() {
      const urlParams = new URLSearchParams(window.location.search);
      const queryTheme = urlParams.get('theme');
      const theme = queryTheme || localStorage.getItem('oikos-theme') || 'dark';
      if (theme === 'dark') {
        document.documentElement.classList.add('dark');
      } else {
        document.documentElement.classList.remove('dark');
      }
      const isSidebarCollapsed = localStorage.getItem('oikos-sidebar-collapsed') === 'true';
      if (isSidebarCollapsed && window.innerWidth >= 768) {
        document.documentElement.classList.add('sidebar-collapsed');
      }
    })();
  