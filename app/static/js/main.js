/**
 * Campus Multimedia Reservation System
 * Main JavaScript — Sidebar toggle, flash auto-dismiss, form validation, modals
 */

document.addEventListener('DOMContentLoaded', function () {

    // --- Auto-dismiss flash messages after 5 seconds ---
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            bsAlert.close();
        }, 5000);
    });

    // --- Sidebar toggle (mobile) ---
    const sidebarToggle = document.getElementById('sidebarToggle');
    const sidebar = document.getElementById('sidebar');
    const sidebarOverlay = document.getElementById('sidebarOverlay');

    if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener('click', function () {
            sidebar.classList.toggle('show');
            if (sidebarOverlay) sidebarOverlay.classList.toggle('show');
        });
    }

    if (sidebarOverlay) {
        sidebarOverlay.addEventListener('click', function () {
            sidebar.classList.remove('show');
            sidebarOverlay.classList.remove('show');
        });
    }

    // --- Delete confirmation modal ---
    const deleteModal = document.getElementById('deleteConfirmModal');
    if (deleteModal) {
        deleteModal.addEventListener('show.bs.modal', function (event) {
            const button = event.relatedTarget;
            const itemName = button.getAttribute('data-item-name');
            const deleteUrl = button.getAttribute('data-delete-url');

            const modalItemName = deleteModal.querySelector('#deleteItemName');
            const modalForm = deleteModal.querySelector('#deleteForm');

            if (modalItemName) modalItemName.textContent = itemName;
            if (modalForm) modalForm.setAttribute('action', deleteUrl);
        });
    }

    // --- Client-side form validation ---
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(function (form) {
        form.addEventListener('submit', function (event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // --- Reject modal (set reservation id) ---
    const rejectModal = document.getElementById('rejectModal');
    if (rejectModal) {
        rejectModal.addEventListener('show.bs.modal', function (event) {
            const button = event.relatedTarget;
            const rejectUrl = button.getAttribute('data-reject-url');
            const modalForm = rejectModal.querySelector('#rejectForm');
            if (modalForm) modalForm.setAttribute('action', rejectUrl);
        });
    }

});
