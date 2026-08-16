(() => {
  const backupTrigger = document.getElementById('backup-trigger');
  const backupPanel = document.getElementById('backup-panel');
  const backupInput = document.getElementById('backup_file');
  const filterButton = document.getElementById('filter-button');
  const filterDropdown = document.getElementById('filter-dropdown');

  if (backupTrigger && backupPanel) {
    backupTrigger.addEventListener('click', () => {
      backupPanel.classList.toggle('hidden');
      if (!backupPanel.classList.contains('hidden')) {
        const input = backupPanel.querySelector('input[type="file"]');
        if (input) {
          input.focus();
        }
      }
    });
  }

  if (backupInput) {
    backupInput.addEventListener('change', () => {
      const file = backupInput.files && backupInput.files[0];
      if (!file) return;
      const label = backupInput.closest('form')?.querySelector('.upload-label');
      if (label) {
        label.textContent = `Backup File: ${file.name}`;
      }
    });
  }

  if (filterButton && filterDropdown) {
    filterButton.addEventListener('click', (event) => {
      event.stopPropagation();
      const isOpen = filterDropdown.classList.toggle('open');
      filterButton.setAttribute('aria-expanded', String(isOpen));
    });

    document.addEventListener('click', (event) => {
      if (!filterButton.contains(event.target) && !filterDropdown.contains(event.target)) {
        filterDropdown.classList.remove('open');
        filterButton.setAttribute('aria-expanded', 'false');
      }
    });
  }
})();