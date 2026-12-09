document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("form").forEach(form => {
    form.addEventListener("submit", () => {
      const button = form.querySelector('button[type="submit"], button:not([type])');
      if (button && !form.reportValidity()) return;
      if (button) { button.dataset.originalText = button.textContent; button.disabled = true; button.textContent = "Please wait…"; }
    });
  });
});
