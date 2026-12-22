/**
 * Small UI helpers: mobile sidebar toggle, loading spinner on navigation,
 * and auto-dismissing flash messages.
 */

document.addEventListener("DOMContentLoaded", () => {
  // --- Mobile sidebar toggle -------------------------------------------
  const toggleBtn = document.getElementById("sidebarToggle");
  const sidebar = document.querySelector(".sidebar");

  if (toggleBtn && sidebar) {
    toggleBtn.addEventListener("click", () => {
      sidebar.classList.toggle("open");
    });

    document.addEventListener("click", (event) => {
      const isClickInsideSidebar = sidebar.contains(event.target);
      const isToggle = toggleBtn.contains(event.target);
      if (!isClickInsideSidebar && !isToggle && sidebar.classList.contains("open")) {
        sidebar.classList.remove("open");
      }
    });
  }

  // --- Loading spinner on internal navigation --------------------------
  const spinner = document.getElementById("loading-spinner");
  if (spinner) {
    document.querySelectorAll("a[href]").forEach((link) => {
      const url = new URL(link.href, window.location.href);
      const isSameOrigin = url.origin === window.location.origin;
      const opensNewTab = link.target === "_blank";
      const isHashLink = link.getAttribute("href").startsWith("#");
      const isModalTrigger = link.hasAttribute("data-bs-toggle");

      if (isSameOrigin && !opensNewTab && !isHashLink && !isModalTrigger) {
        link.addEventListener("click", () => {
          spinner.classList.add("active");
        });
      }
    });

    document.querySelectorAll("form").forEach((form) => {
      form.addEventListener("submit", () => {
        spinner.classList.add("active");
      });
    });
  }

  // --- Auto-dismiss flash messages after 6 seconds ----------------------
  document.querySelectorAll(".flash-stack .alert").forEach((alertEl) => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alertEl);
      bsAlert.close();
    }, 6000);
  });
});
