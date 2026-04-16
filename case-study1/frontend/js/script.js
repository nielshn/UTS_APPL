/**
 * MediTrack Frontend - Full CRUD Integration
 * Microservices: user-service (8001), appointment-service (8002), ehr-service (8003)
 */

// API Base URLs
const API = {
    users: 'http://localhost:8001/api/v1/users',
    appointments: 'http://localhost:8002/api/v1/appointments',
    records: 'http://localhost:8003/api/v1/records'
};

// ==================== TAB NAVIGATION ====================
document.querySelectorAll('.nav-tab').forEach(tab => {
    tab.addEventListener('click', () => {
        document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        tab.classList.add('active');
        document.getElementById(tab.dataset.tab).classList.add('active');
    });
});

// ==================== UTILITY FUNCTIONS ====================
async function fetchJSON(url, options = {}) {
    try {
        const res = await fetch(url, {
            headers: { 'Content-Type': 'application/json', ...options.headers },
            ...options
        });
        if (!res.ok) {
            const error = await res.text();
            throw new Error(`HTTP ${res.status}: ${error}`);
        }
        return res.status === 204 ? null : await res.json();
    } catch (e) {
        console.error(`Fetch error ${url}:`, e);
        throw e;
    }
}

function showToast(message, type = 'success') {
    // Simple toast notification
    const toast = document.createElement('div');
    toast.style.cssText = `
    position: fixed; top: 20px; right: 20px; padding: 1rem 1.5rem; 
    border-radius: 8px; color: white; font-weight: 500; z-index: 1000;
    background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#3b82f6'};
    box-shadow: 0 4px 12px rgba(0,0,0,0.15); animation: slideIn 0.3s ease;
  `;
    toast.textContent = message;
    document.body.appendChild(toast);
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

// Add CSS animations if not present
if (!document.getElementById('toast-styles')) {
    const style = document.createElement('style');
    style.id = 'toast-styles';
    style.textContent = `
    @keyframes slideIn { from { transform: translateX(100%); opacity: 0; } to { transform: translateX(0); opacity: 1; } }
    @keyframes slideOut { from { transform: translateX(0); opacity: 1; } to { transform: translateX(100%); opacity: 0; } }
  `;
    document.head.appendChild(style);
}

// ==================== MODAL UTILITIES ====================
function openModal(modalId) {
    document.getElementById(modalId).style.display = 'flex';
    document.body.style.overflow = 'hidden'; // Prevent background scroll
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
    document.body.style.overflow = '';

    // Reset forms when closing
    if (modalId === 'user-modal') document.getElementById('user-edit-form').reset();
    if (modalId === 'appointment-modal') document.getElementById('appointment-edit-form').reset();
    if (modalId === 'record-modal') document.getElementById('record-edit-form').reset();
}

// Close modal on Escape key
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        ['user-modal', 'appointment-modal', 'record-modal'].forEach(id => {
            const modal = document.getElementById(id);
            if (modal && modal.style.display === 'flex') closeModal(id);
        });
    }
});

// ==================== USERS SERVICE ====================
async function loadUsers() {
    const container = document.getElementById('users-list');
    const countEl = document.getElementById('user-count');

    try {
        const users = await fetchJSON(API.users);
        countEl.textContent = `${users.length} users`;

        if (!users.length) {
            container.innerHTML = `<tr><td colspan="6" class="empty-state">No users found</td></tr>`;
            return;
        }

        container.innerHTML = users.map(u => `
      <tr>
        <td>#${u.id}</td>
        <td><strong>${u.name}</strong></td>
        <td>${u.email}</td>
        <td><span class="card-badge ${u.role === 'doctor' ? 'badge-doctor' : 'badge-patient'}">${u.role}</span></td>
        <td><small>${new Date(u.created_at).toLocaleDateString('id-ID')}</small></td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="editUser(${u.id}, '${u.name}', '${u.email}', '${u.role}')">✏️</button>
          <button class="btn btn-outline btn-sm" style="color:var(--danger)" onclick="deleteUser(${u.id})">🗑️</button>
        </td>
      </tr>
    `).join('');
    } catch (e) {
        container.innerHTML = `<tr><td colspan="6" style="color:var(--danger)">Error loading users</td></tr>`;
        showToast('Failed to load users', 'error');
    }
}

async function createUser(data) {
    try {
        await fetchJSON(API.users, {
            method: 'POST',
            body: JSON.stringify(data)
        });
        showToast('✓ User created successfully');
        loadUsers();
        return true;
    } catch (e) {
        showToast(`Error: ${e.message}`, 'error');
        return false;
    }
}

async function updateUser(id, data) {
    try {
        await fetchJSON(`${API.users}/${id}`, {
            method: 'PATCH',
            body: JSON.stringify(data)
        });
        showToast('✓ User updated successfully');
        loadUsers();
        return true;
    } catch (e) {
        showToast(`Error: ${e.message}`, 'error');
        return false;
    }
}

async function deleteUser(id) {
    if (!confirm('Are you sure you want to delete this user?')) return;

    try {
        await fetchJSON(`${API.users}/${id}`, { method: 'DELETE' });
        showToast('✓ User deleted successfully');
        loadUsers();
    } catch (e) {
        showToast(`Error: ${e.message}`, 'error');
    }
}

// ==================== USERS SERVICE (Updated) ====================

// Ganti window.editUser dengan ini:
window.editUser = function (id, name, email, role) {
    // Populate modal fields
    document.getElementById('edit-user-id').value = id;
    document.getElementById('edit-user-name').value = name;
    document.getElementById('edit-user-email').value = email;
    document.getElementById('edit-user-role').value = role;

    openModal('user-modal');
};

// Handle user edit form submission
document.getElementById('user-edit-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const id = document.getElementById('edit-user-id').value;
    const data = {
        name: document.getElementById('edit-user-name').value,
        role: document.getElementById('edit-user-role').value
    };

    const success = await updateUser(id, data);
    if (success) closeModal('user-modal');
});

// ==================== APPOINTMENTS SERVICE ====================
async function loadAppointments() {
    const tbody = document.getElementById('appointments-list');
    const countEl = document.getElementById('appt-count');

    try {
        const appts = await fetchJSON(API.appointments);
        countEl.textContent = `${appts.length} appointments`;

        if (!appts.length) {
            tbody.innerHTML = `<tr><td colspan="7" class="empty-state">No appointments scheduled</td></tr>`;
            return;
        }

        tbody.innerHTML = appts.map(a => `
      <tr>
        <td>#${a.id}</td>
        <td>P${a.patient_id}</td>
        <td>D${a.doctor_id}</td>
        <td>${new Date(a.scheduled_at).toLocaleString('id-ID')}</td>
        <td><span class="card-badge ${getAppointmentBadgeClass(a.status)}">${a.status}</span></td>
        <td>${a.notes || '-'}</td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="editAppointment(${a.id}, '${a.status}', '${a.notes || ''}')">✏️</button>
          <button class="btn btn-outline btn-sm" style="color:var(--danger)" onclick="deleteAppointment(${a.id})">🗑️</button>
        </td>
      </tr>
    `).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="7" style="color:var(--danger)">Error loading appointments</td></tr>`;
        showToast('Failed to load appointments', 'error');
    }
}

function getAppointmentBadgeClass(status) {
    return {
        'confirmed': 'badge-confirmed',
        'cancelled': 'badge-cancelled',
        'completed': 'badge-doctor',
        'no_show': 'badge-patient'
    }[status] || 'badge-scheduled';
}

async function createAppointment(data) {
    try {
        // Convert datetime-local to ISO string
        const payload = {
            ...data,
            scheduled_at: new Date(data.scheduled_at).toISOString()
        };

        await fetchJSON(API.appointments, {
            method: 'POST',
            body: JSON.stringify(payload)
        });
        showToast('✓ Appointment booked successfully');
        loadAppointments();
        return true;
    } catch (e) {
        showToast(`Error: ${e.message}`, 'error');
        return false;
    }
}

async function updateAppointment(id, data) {
    try {
        await fetchJSON(`${API.appointments}/${id}`, {
            method: 'PATCH',
            body: JSON.stringify(data)
        });
        showToast('✓ Appointment updated successfully');
        loadAppointments();
        return true;
    } catch (e) {
        showToast(`Error: ${e.message}`, 'error');
        return false;
    }
}

async function deleteAppointment(id) {
    if (!confirm('Cancel this appointment?')) return;

    try {
        await fetchJSON(`${API.appointments}/${id}`, { method: 'DELETE' });
        showToast('✓ Appointment cancelled');
        loadAppointments();
    } catch (e) {
        showToast(`Error: ${e.message}`, 'error');
    }
}

// ==================== APPOINTMENTS SERVICE (Updated) ====================

window.editAppointment = function (id, status, notes, scheduledAt) {
    // Populate modal fields
    document.getElementById('edit-appt-id').value = id;
    document.getElementById('edit-appt-status').value = status;
    document.getElementById('edit-appt-notes').value = notes || '';

    // Convert ISO string to datetime-local format
    if (scheduledAt) {
        const dt = new Date(scheduledAt);
        const local = new Date(dt.getTime() - dt.getTimezoneOffset() * 60000);
        document.getElementById('edit-appt-time').value = local.toISOString().slice(0, 16);
    }

    openModal('appointment-modal');
};

// Handle appointment edit form submission
document.getElementById('appointment-edit-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const id = document.getElementById('edit-appt-id').value;
    const data = {
        status: document.getElementById('edit-appt-status').value,
        notes: document.getElementById('edit-appt-notes').value,
        scheduled_at: new Date(document.getElementById('edit-appt-time').value).toISOString()
    };

    const success = await updateAppointment(id, data);
    if (success) closeModal('appointment-modal');
});

// ==================== MEDICAL RECORDS SERVICE ====================
async function loadRecords() {
    const tbody = document.getElementById('records-list');
    const countEl = document.getElementById('record-count');

    try {
        const records = await fetchJSON(API.records);
        countEl.textContent = `${records.length} records`;

        if (!records.length) {
            tbody.innerHTML = `<tr><td colspan="6" class="empty-state">No medical records</td></tr>`;
            return;
        }

        tbody.innerHTML = records.map(r => `
      <tr>
        <td>#${r.id}</td>
        <td>P${r.patient_id}</td>
        <td>D${r.doctor_id}</td>
        <td>${r.diagnosis}</td>
        <td>${r.prescription || '-'}</td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="editRecord(${r.id}, '${r.diagnosis.replace(/'/g, "\\'")}', '${r.prescription?.replace(/'/g, "\\'") || ''}')">✏️</button>
          <button class="btn btn-outline btn-sm" style="color:var(--danger)" onclick="deleteRecord(${r.id})">🗑️</button>
        </td>
      </tr>
    `).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="6" style="color:var(--danger)">Error loading records</td></tr>`;
        showToast('Failed to load records', 'error');
    }
}

async function createRecord(data) {
    try {
        await fetchJSON(API.records, {
            method: 'POST',
            body: JSON.stringify(data)
        });
        showToast('✓ Medical record saved successfully');
        loadRecords();
        return true;
    } catch (e) {
        showToast(`Error: ${e.message}`, 'error');
        return false;
    }
}

async function updateRecord(id, data) {
    try {
        await fetchJSON(`${API.records}/${id}`, {
            method: 'PATCH',
            body: JSON.stringify(data)
        });
        showToast('✓ Record updated successfully');
        loadRecords();
        return true;
    } catch (e) {
        showToast(`Error: ${e.message}`, 'error');
        return false;
    }
}

async function deleteRecord(id) {
    if (!confirm('Delete this medical record? This action cannot be undone.')) return;

    try {
        await fetchJSON(`${API.records}/${id}`, { method: 'DELETE' });
        showToast('✓ Record deleted successfully');
        loadRecords();
    } catch (e) {
        showToast(`Error: ${e.message}`, 'error');
    }
}

// ==================== MEDICAL RECORDS SERVICE (Updated) ====================

window.editRecord = function (id, diagnosis, prescription, labResults) {
    // Populate modal fields
    document.getElementById('edit-record-id').value = id;
    document.getElementById('edit-record-diagnosis').value = diagnosis;
    document.getElementById('edit-record-prescription').value = prescription || '';
    document.getElementById('edit-record-lab').value = labResults || '';

    openModal('record-modal');
};

// Handle record edit form submission
document.getElementById('record-edit-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();

    const id = document.getElementById('edit-record-id').value;
    const data = {
        diagnosis: document.getElementById('edit-record-diagnosis').value,
        prescription: document.getElementById('edit-record-prescription').value,
        lab_results: document.getElementById('edit-record-lab').value || null
    };

    const success = await updateRecord(id, data);
    if (success) closeModal('record-modal');
});

// ==================== FORM HANDLERS ====================
// User Form
document.getElementById('user-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const data = Object.fromEntries(formData);

    const success = await createUser(data);
    if (success) e.target.reset();
});

// Appointment Form
document.getElementById('appointment-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const data = Object.fromEntries(formData);

    const success = await createAppointment(data);
    if (success) e.target.reset();
});

// Record Form
document.getElementById('record-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData(e.target);
    const data = Object.fromEntries(formData);

    const success = await createRecord(data);
    if (success) e.target.reset();
});

// ==================== REFRESH & INIT ====================
async function refreshAll() {
    showToast('Refreshing data...', 'info');
    await Promise.allSettled([
        loadUsers(),
        loadAppointments(),
        loadRecords()
    ]);
    showToast('Data refreshed ✓');
}

// Expose functions to global scope for inline onclick handlers
window.refreshAll = refreshAll;
window.deleteUser = deleteUser;
window.deleteAppointment = deleteAppointment;
window.deleteRecord = deleteRecord;

// Initial load
document.addEventListener('DOMContentLoaded', () => {
    loadUsers();
    loadAppointments();
    loadRecords();
});