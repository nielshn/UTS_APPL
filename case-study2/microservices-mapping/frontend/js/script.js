/**
 * MediTrack Frontend - Full Microservices Integration
 * Services: user(8001), appointment(8002), ehr(8003), pharmacy(8004), payment(8005), analytics(8006)
 */

// API Base URLs
const API = {
    users: 'http://localhost:8001/api/v1/users',
    appointments: 'http://localhost:8002/api/v1/appointments',
    records: 'http://localhost:8003/api/v1/records',
    drugs: 'http://localhost:8004/api/v1/drugs',
    orders: 'http://localhost:8004/api/v1/orders',
    transactions: 'http://localhost:8005/api/v1/transactions',
    invoices: 'http://localhost:8005/api/v1/invoices',
    claims: 'http://localhost:8005/api/v1/claims',
    metrics: 'http://localhost:8006/api/v1/metrics',
    analytics: 'http://localhost:8006/api/v1'
};

// ==================== TAB NAVIGATION ====================
document.querySelectorAll('.nav-tab').forEach(tab => {
    tab.addEventListener('click', () => {
        document.querySelectorAll('.nav-tab').forEach(t => t.classList.remove('active'));
        document.querySelectorAll('.tab-content').forEach(c => c.classList.remove('active'));
        tab.classList.add('active');
        document.getElementById(tab.dataset.tab).classList.add('active');
        // Load data for active tab
        const tabId = tab.dataset.tab;
        if (tabId === 'users') loadUsers();
        else if (tabId === 'appointments') loadAppointments();
        else if (tabId === 'records') loadRecords();
        else if (tabId === 'pharmacy') { loadDrugs(); loadOrders(); }
        else if (tabId === 'payment') { loadTransactions(); loadInvoices(); }
        else if (tabId === 'analytics') { loadMetrics(); }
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
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

function openModal(modalId) {
    document.getElementById(modalId).style.display = 'flex';
    document.body.style.overflow = 'hidden';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
    document.body.style.overflow = '';
    // Reset forms
    const form = document.querySelector(`#${modalId} form`);
    if (form) form.reset();
}

document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        ['user-modal', 'appointment-modal', 'stock-modal', 'txn-status-modal'].forEach(id => {
            const modal = document.getElementById(id);
            if (modal && modal.style.display === 'flex') closeModal(id);
        });
    }
});

// Tambah di bagian utility functions
async function fetchUsersByRole(role) {
    try {
        const res = await fetch(`${API.users}/?role=${role}`);
        if (!res.ok) throw new Error(`Failed to fetch ${role}s`);
        return await res.json();
    } catch (e) {
        console.error(`Error fetching ${role}s:`, e);
        return [];
    }
}

async function fetchAppointments() {
    try {
        const res = await fetch(API.appointments);
        if (!res.ok) throw new Error('Failed to fetch appointments');
        return await res.json();
    } catch (e) {
        console.error('Error fetching appointments:', e);
        return [];
    }
}

async function fetchDrugs() {
    try {
        const res = await fetch(API.drugs);
        if (!res.ok) throw new Error('Failed to fetch drugs');
        return await res.json();
    } catch (e) {
        console.error('Error fetching drugs:', e);
        return [];
    }
}

async function fetchRecords() {
    try {
        const res = await fetch(API.records);
        if (!res.ok) throw new Error('Failed to fetch records');
        return await res.json();
    } catch (e) {
        console.error('Error fetching records:', e);
        return [];
    }
}

// ==================== USERS SERVICE ====================
async function loadUsers() {
    const tbody = document.getElementById('users-list');
    const countEl = document.getElementById('user-count');
    try {
        const users = await fetchJSON(API.users);
        countEl.textContent = `${users.length} users`;
        if (!users.length) {
            tbody.innerHTML = `<tr><td colspan="6" class="empty-state">No users found</td></tr>`;
            return;
        }
        tbody.innerHTML = users.map(u => `
      <tr>
        <td>#${u.id}</td><td><strong>${u.name}</strong></td><td>${u.email}</td>
        <td><span class="card-badge ${u.role === 'doctor' ? 'badge-doctor' : 'badge-patient'}">${u.role}</span></td>
        <td><small>${new Date(u.created_at).toLocaleDateString('id-ID')}</small></td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="editUser(${u.id},'${u.name}','${u.email}','${u.role}')">✏️</button>
          <button class="btn btn-outline btn-sm" style="color:var(--danger)" onclick="deleteUser(${u.id})">🗑️</button>
        </td>
      </tr>`).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="6" style="color:var(--danger)">Error loading users</td></tr>`;
        showToast('Failed to load users', 'error');
    }
}

async function createUser(data) {
    await fetchJSON(API.users, { method: 'POST', body: JSON.stringify(data) });
    showToast('✓ User created');
    loadUsers();
}

async function updateUser(id, data) {
    await fetchJSON(`${API.users}/${id}`, { method: 'PATCH', body: JSON.stringify(data) });
    showToast('✓ User updated');
    loadUsers();
}

async function deleteUser(id) {
    if (!confirm('Delete this user?')) return;
    await fetchJSON(`${API.users}/${id}`, { method: 'DELETE' });
    showToast('✓ User deleted');
    loadUsers();
}

window.editUser = function (id, name, email, role) {
    document.getElementById('edit-user-id').value = id;
    document.getElementById('edit-user-name').value = name;
    document.getElementById('edit-user-email').value = email;
    document.getElementById('edit-user-role').value = role;
    openModal('user-modal');
};

document.getElementById('user-edit-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const id = document.getElementById('edit-user-id').value;
    const data = {
        name: document.getElementById('edit-user-name').value,
        role: document.getElementById('edit-user-role').value
    };
    await updateUser(id, data);
    closeModal('user-modal');
});

document.getElementById('user-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    await createUser(data);
    e.target.reset();
});

// ==================== APPOINTMENTS SERVICE ====================
// Update loadAppointments() untuk menampilkan nama patient/doctor
async function loadAppointments() {
    const tbody = document.getElementById('appointments-list');
    const countEl = document.getElementById('appt-count');

    try {
        const [appts, users] = await Promise.all([
            fetchJSON(API.appointments),
            fetchUsersByRole(null) // Fetch all users for name lookup
        ]);

        // Create user lookup map
        const userMap = new Map(users.map(u => [u.id, u]));

        countEl.textContent = `${appts.length} appointments`;

        if (!appts.length) {
            tbody.innerHTML = `<tr><td colspan="7" class="empty-state">No appointments</td></tr>`;
            return;
        }

        tbody.innerHTML = appts.map(a => {
            const patient = userMap.get(a.patient_id);
            const doctor = userMap.get(a.doctor_id);
            return `
      <tr>
        <td>#${a.id}</td>
        <td>${patient ? patient.name : `P${a.patient_id}`}</td>
        <td>${doctor ? doctor.name : `D${a.doctor_id}`}</td>
        <td>${new Date(a.scheduled_at).toLocaleString('id-ID')}</td>
        <td><span class="card-badge ${getApptBadge(a.status)}">${a.status}</span></td>
        <td>${a.notes || '-'}</td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="editAppt(${a.id},'${a.status}','${a.notes || ''}','${a.scheduled_at}')">✏️</button>
          <button class="btn btn-outline btn-sm" style="color:var(--danger)" onclick="deleteAppt(${a.id})">🗑️</button>
        </td>
      </tr>`;
        }).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="7" style="color:var(--danger)">Error loading appointments</td></tr>`;
    }
}

function getApptBadge(status) {
    return { confirmed: 'badge-confirmed', cancelled: 'badge-cancelled', completed: 'badge-doctor' }[status] || 'badge-scheduled';
}

async function createAppointment(data) {
    const payload = { ...data, scheduled_at: new Date(data.scheduled_at).toISOString() };
    await fetchJSON(API.appointments, { method: 'POST', body: JSON.stringify(payload) });
    showToast('✓ Appointment booked');
    loadAppointments();
}

async function updateAppointment(id, data) {
    if (data.scheduled_at) data.scheduled_at = new Date(data.scheduled_at).toISOString();
    await fetchJSON(`${API.appointments}/${id}`, { method: 'PATCH', body: JSON.stringify(data) });
    showToast('✓ Appointment updated');
    loadAppointments();
}

async function deleteAppt(id) {
    if (!confirm('Cancel this appointment?')) return;
    await fetchJSON(`${API.appointments}/${id}`, { method: 'DELETE' });
    showToast('✓ Appointment cancelled');
    loadAppointments();
}

window.editAppt = function (id, status, notes, scheduledAt) {
    document.getElementById('edit-appt-id').value = id;
    document.getElementById('edit-appt-status').value = status;
    document.getElementById('edit-appt-notes').value = notes;
    if (scheduledAt) {
        const dt = new Date(scheduledAt);
        document.getElementById('edit-appt-time').value = new Date(dt.getTime() - dt.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
    }
    openModal('appointment-modal');
};

document.getElementById('appointment-edit-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const id = document.getElementById('edit-appt-id').value;
    const data = {
        status: document.getElementById('edit-appt-status').value,
        notes: document.getElementById('edit-appt-notes').value,
        scheduled_at: document.getElementById('edit-appt-time').value
    };
    await updateAppointment(id, data);
    closeModal('appointment-modal');
});

document.getElementById('appointment-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    await createAppointment(data);
    e.target.reset();
});

// ==================== EHR SERVICE ====================
async function loadRecords() {
    const tbody = document.getElementById('records-list');
    const countEl = document.getElementById('record-count');
    try {
        const records = await fetchJSON(API.records);
        countEl.textContent = `${records.length} records`;
        if (!records.length) {
            tbody.innerHTML = `<tr><td colspan="7" class="empty-state">No medical records</td></tr>`;
            return;
        }
        tbody.innerHTML = records.map(r => `
      <tr>
        <td>#${r.id}</td><td>P${r.patient_id}</td><td>D${r.doctor_id}</td>
        <td>${r.diagnosis}</td><td>${r.prescription || '-'}</td>
        <td><small>${new Date(r.created_at).toLocaleDateString('id-ID')}</small></td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="editRecord(${r.id},'${r.diagnosis.replace(/'/g, "\\'")}','${(r.prescription || '').replace(/'/g, "\\'")}')">✏️</button>
          <button class="btn btn-outline btn-sm" style="color:var(--danger)" onclick="deleteRecord(${r.id})">🗑️</button>
        </td>
      </tr>`).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="7" style="color:var(--danger)">Error</td></tr>`;
        showToast('Failed to load records', 'error');
    }
}

async function createRecord(data) {
    await fetchJSON(API.records, { method: 'POST', body: JSON.stringify(data) });
    showToast('✓ Record saved');
    loadRecords();
}

async function updateRecord(id, data) {
    await fetchJSON(`${API.records}/${id}`, { method: 'PATCH', body: JSON.stringify(data) });
    showToast('✓ Record updated');
    loadRecords();
}

async function deleteRecord(id) {
    if (!confirm('Delete this medical record?')) return;
    await fetchJSON(`${API.records}/${id}`, { method: 'DELETE' });
    showToast('✓ Record deleted');
    loadRecords();
}

window.editRecord = function (id, diagnosis, prescription) {
    document.getElementById('edit-record-id').value = id;
    document.getElementById('edit-record-diagnosis').value = diagnosis;
    document.getElementById('edit-record-prescription').value = prescription;
    openModal('record-modal');
};

document.getElementById('record-edit-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const id = document.getElementById('edit-record-id').value;
    const data = {
        diagnosis: document.getElementById('edit-record-diagnosis').value,
        prescription: document.getElementById('edit-record-prescription').value
    };
    await updateRecord(id, data);
    closeModal('record-modal');
});

document.getElementById('record-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    await createRecord(data);
    e.target.reset();
});

// ==================== PHARMACY SERVICE ====================
async function loadDrugs() {
    const tbody = document.getElementById('drugs-list');
    const countEl = document.getElementById('drug-count');
    try {
        const drugs = await fetchJSON(API.drugs);
        countEl.textContent = `${drugs.length} drugs`;
        if (!drugs.length) {
            tbody.innerHTML = `<tr><td colspan="6" class="empty-state">No drugs</td></tr>`;
            return;
        }
        tbody.innerHTML = drugs.map(d => `
      <tr>
        <td>#${d.id}</td><td><strong>${d.name}</strong></td><td>IDR ${d.price.toLocaleString()}</td>
        <td>${d.stock}</td><td>${d.requires_prescription ? '✅' : '-'}</td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="editStock(${d.id},'${d.name}',${d.stock})">📦</button>
          <button class="btn btn-outline btn-sm" style="color:var(--danger)" onclick="deleteDrug(${d.id})">🗑️</button>
        </td>
      </tr>`).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="6" style="color:var(--danger)">Error</td></tr>`;
    }
}

async function loadOrders() {
    const tbody = document.getElementById('orders-list');
    const countEl = document.getElementById('order-count');
    try {
        const orders = await fetchJSON(API.orders);
        countEl.textContent = `${orders.length} orders`;
        if (!orders.length) {
            tbody.innerHTML = `<tr><td colspan="8" class="empty-state">No orders</td></tr>`;
            return;
        }
        tbody.innerHTML = orders.map(o => `
      <tr>
        <td>#${o.id}</td><td>R${o.record_id}</td><td>P${o.patient_id}</td><td>D${o.drug_id}</td>
        <td>${o.quantity}</td><td>IDR ${o.total_price.toLocaleString()}</td>
        <td><span class="card-badge ${getOrderBadge(o.status)}">${o.status}</span></td>
        <td><button class="btn btn-outline btn-sm" onclick="updateOrderStatus(${o.id},'${o.status}')">✏️</button></td>
      </tr>`).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="8" style="color:var(--danger)">Error</td></tr>`;
    }
}

function getOrderBadge(status) {
    return { ready: 'badge-confirmed', picked_up: 'badge-doctor', cancelled: 'badge-cancelled' }[status] || 'badge-scheduled';
}

async function createDrug(data) {
    await fetchJSON(API.drugs, { method: 'POST', body: JSON.stringify(data) });
    showToast('✓ Drug added');
    loadDrugs();
}

async function createOrder(data) {
    await fetchJSON(API.orders, { method: 'POST', body: JSON.stringify(data) });
    showToast('✓ Order created');
    loadOrders();
}

async function updateStock(drugId, quantity) {
    await fetchJSON(`${API.drugs}/${drugId}/stock?quantity=${quantity}`);
    showToast('✓ Stock updated');
    loadDrugs();
}

async function updateOrderStatus(orderId, status) {
    await fetchJSON(`${API.orders}/${orderId}/status?status=${status}`);
    showToast('✓ Order status updated');
    loadOrders();
}

async function deleteDrug(id) {
    if (!confirm('Delete this drug?')) return;
    await fetchJSON(`${API.drugs}/${id}`, { method: 'DELETE' });
    showToast('✓ Drug deleted');
    loadDrugs();
}

window.editStock = function (id, name, stock) {
    document.getElementById('edit-drug-id').value = id;
    document.getElementById('edit-drug-name').value = name;
    document.getElementById('current-stock').value = stock;
    document.getElementById('stock-adjust').value = '';
    openModal('stock-modal');
};

document.getElementById('stock-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const id = document.getElementById('edit-drug-id').value;
    const qty = parseInt(document.getElementById('stock-adjust').value);
    await updateStock(id, qty);
    closeModal('stock-modal');
});

document.getElementById('drug-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    data.price = parseFloat(data.price);
    data.stock = parseInt(data.stock);
    data.requires_prescription = e.target.requires_prescription.checked;
    await createDrug(data);
    e.target.reset();
});

document.getElementById('order-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    data.record_id = parseInt(data.record_id);
    data.patient_id = parseInt(data.patient_id);
    data.drug_id = parseInt(data.drug_id);
    data.quantity = parseInt(data.quantity);
    await createOrder(data);
    e.target.reset();
});

// ==================== PAYMENT SERVICE ====================
async function loadTransactions() {
    const tbody = document.getElementById('transactions-list');
    const countEl = document.getElementById('txn-count');
    try {
        const txns = await fetchJSON(API.transactions);
        countEl.textContent = `${txns.length} transactions`;
        if (!txns.length) {
            tbody.innerHTML = `<tr><td colspan="7" class="empty-state">No transactions</td></tr>`;
            return;
        }
        tbody.innerHTML = txns.map(t => `
      <tr>
        <td>#${t.id}</td><td>A${t.appointment_id}</td><td>P${t.patient_id}</td>
        <td>IDR ${t.amount.toLocaleString()}</td><td>${t.payment_method}</td>
        <td><span class="card-badge ${getTxnBadge(t.status)}">${t.status}</span></td>
        <td><button class="btn btn-outline btn-sm" onclick="editTxnStatus(${t.id},'${t.status}','${t.external_ref || ''}')">✏️</button></td>
      </tr>`).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="7" style="color:var(--danger)">Error</td></tr>`;
    }
}

async function loadInvoices() {
    const tbody = document.getElementById('invoices-list');
    try {
        // Simplified: show transactions with claim info
        const txns = await fetchJSON(API.transactions);
        const withClaims = txns.filter(t => t.insurance_claim_id);
        if (!withClaims.length) {
            tbody.innerHTML = `<tr><td colspan="6" class="empty-state">No invoices/claims</td></tr>`;
            return;
        }
        tbody.innerHTML = withClaims.map(t => `
      <tr>
        <td>INV-${t.id}</td><td>#${t.id}</td><td>IDR ${t.amount.toLocaleString()}</td>
        <td>-</td><td>${t.status === 'paid' ? '✅' : '-'}</td>
        <td>${t.insurance_claim_id || '-'}</td>
      </tr>`).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="6" style="color:var(--danger)">Error</td></tr>`;
    }
}

function getTxnBadge(status) {
    return { paid: 'badge-confirmed', failed: 'badge-cancelled', claimed: 'badge-doctor' }[status] || 'badge-scheduled';
}

async function createTransaction(data) {
    data.amount = parseFloat(data.amount);
    await fetchJSON(API.transactions, { method: 'POST', body: JSON.stringify(data) });
    showToast('✓ Transaction created');
    loadTransactions();
}

async function createInvoice(data) {
    data.transaction_id = parseInt(data.transaction_id);
    data.total_amount = parseFloat(data.total_amount);
    data.due_days = parseInt(data.due_days);
    await fetchJSON(API.invoices, { method: 'POST', body: JSON.stringify(data) });
    showToast('✓ Invoice generated');
    loadInvoices();
}

async function updateTxnStatus(txnId, status, externalRef) {
    const url = `${API.transactions}/${txnId}/status?status=${status}${externalRef ? `&external_ref=${externalRef}` : ''}`;
    await fetchJSON(url, { method: 'PATCH' });
    showToast('✓ Transaction status updated');
    loadTransactions();
}

async function submitClaim(txnId, provider, reference) {
    await fetchJSON(`${API.claims}/${txnId}/submit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ claim_provider: provider, claim_reference: reference })
    });
    showToast('✓ Claim submitted');
    loadTransactions();
    loadInvoices();
}

window.editTxnStatus = function (id, status, externalRef) {
    document.getElementById('edit-txn-id').value = id;
    document.getElementById('edit-txn-status').value = status;
    document.getElementById('edit-txn-external').value = externalRef;
    openModal('txn-status-modal');
};

document.getElementById('txn-status-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const id = document.getElementById('edit-txn-id').value;
    const status = document.getElementById('edit-txn-status').value;
    const external = document.getElementById('edit-txn-external').value;
    await updateTxnStatus(id, status, external);
    closeModal('txn-status-modal');
});

document.getElementById('transaction-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    await createTransaction(data);
    e.target.reset();
});

document.getElementById('invoice-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    await createInvoice(data);
    e.target.reset();
});

// ==================== ANALYTICS SERVICE ====================
async function loadMetrics() {
    const tbody = document.getElementById('metrics-list');
    const countEl = document.getElementById('metric-count');
    try {
        const metrics = await fetchJSON(API.metrics);
        countEl.textContent = `${metrics.length} metrics`;
        if (!metrics.length) {
            tbody.innerHTML = `<tr><td colspan="5" class="empty-state">No metrics</td></tr>`;
            return;
        }
        tbody.innerHTML = metrics.slice(0, 20).map(m => `
      <tr>
        <td>#${m.id}</td><td>${m.metric_name}</td><td>${m.metric_value}</td>
        <td>${m.dimension || '-'}:${m.dimension_value || '-'}</td>
        <td><small>${new Date(m.timestamp).toLocaleString('id-ID')}</small></td>
      </tr>`).join('');
    } catch (e) {
        tbody.innerHTML = `<tr><td colspan="5" style="color:var(--danger)">Error</td></tr>`;
    }
}

async function ingestMetric(data) {
    if (data.extra_metadata) {
        try { data.extra_metadata = JSON.parse(data.extra_metadata); }
        catch { delete data.extra_metadata; }
    }
    data.metric_value = parseFloat(data.metric_value);
    await fetchJSON(API.metrics, { method: 'POST', body: JSON.stringify(data) });
    showToast('✓ Metric ingested');
    loadMetrics();
}

async function runQuery(data) {
    const payload = {
        metric_name: data.metric_name,
        start_date: new Date(data.start_date).toISOString(),
        end_date: new Date(data.end_date).toISOString(),
        aggregation: data.aggregation
    };
    if (data.dimension) payload.dimension = data.dimension;
    if (data.dimension_value) payload.dimension_value = data.dimension_value;

    const result = await fetchJSON(`${API.analytics}/dashboard/query`, {
        method: 'POST',
        body: JSON.stringify(payload)
    });

    const resultsDiv = document.getElementById('query-results');
    resultsDiv.innerHTML = `<pre>${JSON.stringify(result, null, 2)}</pre>`;
    showToast('✓ Query executed');
}

document.getElementById('metric-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    await ingestMetric(data);
    e.target.reset();
});

document.getElementById('query-form')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    const data = Object.fromEntries(new FormData(e.target));
    await runQuery(data);
});

// Set default dates for query
document.addEventListener('DOMContentLoaded', () => {
    const today = new Date().toISOString().split('T')[0];
    const monthAgo = new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0];
    document.getElementById('query-start').value = monthAgo;
    document.getElementById('query-end').value = today;
});

// ==================== REFRESH & INIT ====================
async function refreshAll() {
    showToast('Refreshing data...', 'info');
    const activeTab = document.querySelector('.nav-tab.active').dataset.tab;
    if (activeTab === 'users') loadUsers();
    else if (activeTab === 'appointments') loadAppointments();
    else if (activeTab === 'records') loadRecords();
    else if (activeTab === 'pharmacy') { loadDrugs(); loadOrders(); }
    else if (activeTab === 'payment') { loadTransactions(); loadInvoices(); }
    else if (activeTab === 'analytics') { loadMetrics(); }
    showToast('Data refreshed ✓');
}

window.refreshAll = refreshAll;
window.deleteUser = deleteUser;
window.deleteAppt = deleteAppt;
window.deleteRecord = deleteRecord;
window.deleteDrug = deleteDrug;

// Initial load
document.addEventListener('DOMContentLoaded', () => {
    loadUsers();
});