/* ============================================================
   tasks.js — Task Manager Dashboard logic for TaskFlow Frontend

   Covers:
   - Dashboard initialisation & auth guard
   - Task CRUD (list, create, update, delete)
   - Stats loading
   - Sidebar navigation + status filtering
   - Priority chip filtering
   - Search with debounce
   - Pagination
   - Modal management
   - Toast notifications
   ============================================================ */

'use strict';

// ── Ensure auth module is loaded ────────────────────────────────
const { API, TokenStore, authFetch, logout, setButtonLoading } = window.TaskFlowAuth;
const TASKS_URL = API_BASE => `${API_BASE}/tasks/`;
const TASK_URL  = (API_BASE, id) => `${API_BASE}/tasks/${id}/`;
const STATS_URL = API_BASE => `${API_BASE}/tasks/stats/`;

// Re-use API_BASE from auth.js
const API_BASE_V1 = 'http://127.0.0.1:8000/api/v1';

// ── State ────────────────────────────────────────────────────────
const State = {
  statusFilter:   'all',
  priorityFilter: 'all',
  searchQuery:    '',
  currentPage:    1,
  nextUrl:        null,
  prevUrl:        null,
  totalCount:     0,
  deleteTargetId: null,
  editMode:       false,
};

// ── Toast ────────────────────────────────────────────────────────

let toastTimer = null;

function showToast(message, type = 'success') {
  const toast = document.getElementById('toast');
  if (!toast) return;
  clearTimeout(toastTimer);
  toast.textContent = message;
  toast.className   = `toast toast-${type} show`;
  toastTimer = setTimeout(() => toast.classList.remove('show'), 3000);
}

// ── Stats ────────────────────────────────────────────────────────

async function loadStats() {
  try {
    const data = await authFetch(`${API_BASE_V1}/tasks/stats/`);
    const stats = data.data || {};
    setStatNum('stat-total-num',    stats.total ?? '—');
    setStatNum('stat-pending-num',  stats.by_status?.pending ?? 0);
    setStatNum('stat-progress-num', stats.by_status?.in_progress ?? 0);
    setStatNum('stat-done-num',     stats.by_status?.completed ?? 0);
  } catch {
    // Silently fail — stats are not critical
  }
}

function setStatNum(id, value) {
  const el = document.getElementById(id);
  if (el) el.textContent = value;
}

// ── Task list ────────────────────────────────────────────────────

async function loadTasks(url = null) {
  showLoadingState(true);

  // Build URL
  if (!url) {
    const params = new URLSearchParams();
    if (State.statusFilter   !== 'all') params.set('status',   State.statusFilter);
    if (State.priorityFilter !== 'all') params.set('priority', State.priorityFilter);
    if (State.searchQuery)              params.set('search',   State.searchQuery);
    params.set('page', State.currentPage);
    url = `${API_BASE_V1}/tasks/?${params.toString()}`;
  }

  try {
    const response = await authFetch(url);

    // DRF paginated response
    const results = response.results ?? response.data ?? [];
    State.nextUrl   = response.next   ?? null;
    State.prevUrl   = response.previous ?? null;
    State.totalCount= response.count  ?? results.length;

    renderTasks(results);
    renderPagination();
    loadStats();
  } catch (err) {
    showToast(err.message || 'Failed to load tasks.', 'error');
    showLoadingState(false);
  }
}

function showLoadingState(loading) {
  const loadEl  = document.getElementById('loading-state');
  const emptyEl = document.getElementById('empty-state');
  if (loadEl)  loadEl.classList.toggle('hidden', !loading);
  if (emptyEl) emptyEl.classList.add('hidden');
}

// ── Render tasks ─────────────────────────────────────────────────

function renderTasks(tasks) {
  const grid    = document.getElementById('task-grid');
  const loadEl  = document.getElementById('loading-state');
  const emptyEl = document.getElementById('empty-state');

  if (!grid) return;

  // Remove old task cards (keep loading + empty state nodes)
  Array.from(grid.querySelectorAll('.task-card')).forEach(c => c.remove());

  if (loadEl) loadEl.classList.add('hidden');

  if (!tasks || tasks.length === 0) {
    if (emptyEl) emptyEl.classList.remove('hidden');
    return;
  }
  if (emptyEl) emptyEl.classList.add('hidden');

  tasks.forEach((task, idx) => {
    const card = buildTaskCard(task, idx);
    grid.appendChild(card);
  });
}

function buildTaskCard(task, idx) {
  const card = document.createElement('article');
  card.className = 'task-card';
  card.setAttribute('data-priority', task.priority);
  card.setAttribute('data-id', task.id);
  card.setAttribute('role', 'listitem');
  card.style.animationDelay = `${idx * 40}ms`;

  const isOverdue = task.due_date && new Date(task.due_date) < new Date() && task.status !== 'completed';

  card.innerHTML = `
    <div class="task-card-header">
      <h3 class="task-title-text">${escHtml(task.title)}</h3>
      <div class="task-card-actions" role="group" aria-label="Task actions">
        <button class="btn-icon btn-edit"   data-id="${task.id}" title="Edit task"   aria-label="Edit ${escHtml(task.title)}">✏️</button>
        <button class="btn-icon btn-delete" data-id="${task.id}" title="Delete task" aria-label="Delete ${escHtml(task.title)}">🗑️</button>
      </div>
    </div>
    ${task.description ? `<p class="task-description">${escHtml(task.description)}</p>` : ''}
    <div class="task-meta">
      <span class="badge badge-status-${task.status}">${formatStatus(task.status)}</span>
      <span class="badge badge-priority-${task.priority}">${capitalize(task.priority)}</span>
    </div>
    ${task.due_date ? `
      <div class="task-due ${isOverdue ? 'overdue' : ''}">
        <span aria-hidden="true">${isOverdue ? '⚠️' : '📅'}</span>
        ${isOverdue ? 'Overdue: ' : 'Due: '}${formatDate(task.due_date)}
      </div>` : ''}
  `;

  // Wire up action buttons
  card.querySelector('.btn-edit').addEventListener('click', () => openEditModal(task));
  card.querySelector('.btn-delete').addEventListener('click', () => openDeleteModal(task));

  return card;
}

// ── Pagination ──────────────────────────────────────────────────

function renderPagination() {
  const container = document.getElementById('pagination');
  if (!container) return;
  container.innerHTML = '';

  const prevBtn = document.createElement('button');
  prevBtn.className   = 'page-btn';
  prevBtn.textContent = '← Prev';
  prevBtn.disabled    = !State.prevUrl;
  prevBtn.id          = 'prev-page-btn';
  prevBtn.setAttribute('aria-label', 'Previous page');
  prevBtn.addEventListener('click', () => {
    if (State.prevUrl) { State.currentPage--; loadTasks(State.prevUrl); }
  });

  const nextBtn = document.createElement('button');
  nextBtn.className   = 'page-btn';
  nextBtn.textContent = 'Next →';
  nextBtn.disabled    = !State.nextUrl;
  nextBtn.id          = 'next-page-btn';
  nextBtn.setAttribute('aria-label', 'Next page');
  nextBtn.addEventListener('click', () => {
    if (State.nextUrl) { State.currentPage++; loadTasks(State.nextUrl); }
  });

  if (State.prevUrl || State.nextUrl) {
    container.appendChild(prevBtn);
    container.appendChild(nextBtn);
  }
}

// ── Create Modal ─────────────────────────────────────────────────

function openCreateModal() {
  State.editMode = false;
  document.getElementById('modal-title').textContent  = 'New Task';
  document.getElementById('task-submit-btn').querySelector('.btn-text').textContent = 'Create Task';
  document.getElementById('task-id').value            = '';
  document.getElementById('task-form').reset();
  document.getElementById('modal-alert')?.classList.add('hidden');
  clearTaskFormErrors();

  // Default due date to tomorrow
  const tom = new Date();
  tom.setDate(tom.getDate() + 1);
  document.getElementById('task-due-date').value = tom.toISOString().split('T')[0];

  showModal('task-modal-overlay');
}

function openEditModal(task) {
  State.editMode = true;
  document.getElementById('modal-title').textContent = 'Edit Task';
  document.getElementById('task-submit-btn').querySelector('.btn-text').textContent = 'Save Changes';
  document.getElementById('task-id').value       = task.id;
  document.getElementById('task-title').value    = task.title || '';
  document.getElementById('task-description').value = task.description || '';
  document.getElementById('task-status').value   = task.status || 'pending';
  document.getElementById('task-priority').value = task.priority || 'medium';
  document.getElementById('task-due-date').value = task.due_date || '';
  document.getElementById('modal-alert')?.classList.add('hidden');
  clearTaskFormErrors();
  showModal('task-modal-overlay');
}

function openDeleteModal(task) {
  State.deleteTargetId = task.id;
  const nameEl = document.getElementById('delete-task-name');
  if (nameEl) nameEl.textContent = `"${task.title}"`;
  showModal('delete-modal-overlay');
}

function showModal(overlayId) {
  const el = document.getElementById(overlayId);
  if (el) {
    el.classList.remove('hidden');
    // Trap focus on first focusable element
    const firstInput = el.querySelector('input, select, textarea, button');
    if (firstInput) setTimeout(() => firstInput.focus(), 100);
  }
}

function hideModal(overlayId) {
  const el = document.getElementById(overlayId);
  if (el) el.classList.add('hidden');
}

function clearTaskFormErrors() {
  ['task-title-error', 'task-due-date-error'].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.textContent = '';
  });
  document.querySelectorAll('#task-form .form-input').forEach(inp => inp.classList.remove('is-invalid'));
}

// ── Task form submit ─────────────────────────────────────────────

async function handleTaskSubmit(e) {
  e.preventDefault();
  clearTaskFormErrors();

  const id          = document.getElementById('task-id').value;
  const title       = document.getElementById('task-title').value.trim();
  const description = document.getElementById('task-description').value.trim();
  const status      = document.getElementById('task-status').value;
  const priority    = document.getElementById('task-priority').value;
  const due_date    = document.getElementById('task-due-date').value || null;

  if (!title) {
    const errEl = document.getElementById('task-title-error');
    const inp   = document.getElementById('task-title');
    if (errEl) errEl.textContent = 'Title is required.';
    if (inp)   inp.classList.add('is-invalid');
    return;
  }

  setButtonLoading('task-submit-btn', true);

  const payload = { title, description, status, priority, due_date };
  const isEdit  = State.editMode && id;
  const url     = isEdit
    ? `${API_BASE_V1}/tasks/${id}/`
    : `${API_BASE_V1}/tasks/`;
  const method  = isEdit ? 'PATCH' : 'POST';

  try {
    await authFetch(url, { method, body: JSON.stringify(payload) });
    hideModal('task-modal-overlay');
    showToast(isEdit ? '✓ Task updated!' : '✓ Task created!', 'success');
    State.currentPage = 1;
    loadTasks();
  } catch (err) {
    const alertEl = document.getElementById('modal-alert');
    if (alertEl) {
      alertEl.className   = 'alert alert-error';
      alertEl.textContent = err.message || 'Failed to save task.';
      alertEl.classList.remove('hidden');
    }
    if (err.errors) {
      Object.entries(err.errors).forEach(([field, msgs]) => {
        const errEl = document.getElementById(`task-${field.replace('_','-')}-error`);
        const inp   = document.getElementById(`task-${field.replace('_','-')}`);
        if (errEl) errEl.textContent = Array.isArray(msgs) ? msgs[0] : msgs;
        if (inp)   inp.classList.add('is-invalid');
      });
    }
  } finally {
    setButtonLoading('task-submit-btn', false);
  }
}

// ── Delete task ──────────────────────────────────────────────────

async function handleDeleteConfirm() {
  if (!State.deleteTargetId) return;
  setButtonLoading('delete-confirm-btn', true);

  try {
    await authFetch(`${API_BASE_V1}/tasks/${State.deleteTargetId}/`, { method: 'DELETE' });
    hideModal('delete-modal-overlay');
    showToast('🗑 Task deleted.', 'info');
    State.deleteTargetId = null;
    loadTasks();
  } catch (err) {
    showToast(err.message || 'Failed to delete task.', 'error');
  } finally {
    setButtonLoading('delete-confirm-btn', false);
  }
}

// ── Sidebar user info ────────────────────────────────────────────

function renderUserInfo() {
  const user = TokenStore.user;
  if (!user) return;

  const usernameEl = document.getElementById('sidebar-username');
  const roleEl     = document.getElementById('sidebar-role');
  const avatarEl   = document.getElementById('user-avatar');

  if (usernameEl) usernameEl.textContent = user.username || user.email || '—';
  if (roleEl) {
    roleEl.textContent  = capitalize(user.role || 'user');
    roleEl.className    = `user-role badge badge-role-${user.role || 'user'}`;
  }
  if (avatarEl) {
    avatarEl.textContent = (user.username || user.email || 'U')[0].toUpperCase();
  }
}

// ── Filter helpers ──────────────────────────────────────────────

function updatePageTitle() {
  const titleEl    = document.getElementById('page-title');
  const subtitleEl = document.getElementById('page-subtitle');

  const statusLabel = {
    all: 'All Tasks', pending: 'Pending Tasks',
    in_progress: 'In Progress', completed: 'Completed Tasks', cancelled: 'Cancelled Tasks',
  }[State.statusFilter] || 'Tasks';

  if (titleEl)    titleEl.textContent    = statusLabel;
  if (subtitleEl) subtitleEl.textContent = State.searchQuery
    ? `Searching for "${State.searchQuery}"`
    : `Showing ${State.priorityFilter === 'all' ? 'all priorities' : State.priorityFilter + ' priority'}`;
}

// ── Debounce ────────────────────────────────────────────────────

function debounce(fn, ms) {
  let timer;
  return (...args) => { clearTimeout(timer); timer = setTimeout(() => fn(...args), ms); };
}

// ── Main dashboard init ──────────────────────────────────────────

function initDashboard() {
  // Auth guard — redirect to login if not authenticated
  if (!TokenStore.access) {
    window.location.href = 'index.html';
    return;
  }

  renderUserInfo();
  loadTasks();

  // ── Sidebar navigation ───────────────────────────────────────
  document.querySelectorAll('.nav-item').forEach(item => {
    item.addEventListener('click', (e) => {
      e.preventDefault();
      document.querySelectorAll('.nav-item').forEach(i => i.classList.remove('active'));
      item.classList.add('active');
      State.statusFilter = item.dataset.filter || 'all';
      State.currentPage  = 1;
      updatePageTitle();
      loadTasks();
    });
  });

  // ── Priority chips ───────────────────────────────────────────
  document.querySelectorAll('.chip').forEach(chip => {
    chip.addEventListener('click', () => {
      document.querySelectorAll('.chip').forEach(c => c.classList.remove('active'));
      chip.classList.add('active');
      State.priorityFilter = chip.dataset.priority || 'all';
      State.currentPage    = 1;
      loadTasks();
    });
  });

  // Activate "All Priorities" chip by default
  document.getElementById('chip-all')?.classList.add('active');

  // ── Search ───────────────────────────────────────────────────
  const searchInput = document.getElementById('task-search');
  if (searchInput) {
    const debouncedSearch = debounce((val) => {
      State.searchQuery  = val.trim();
      State.currentPage  = 1;
      updatePageTitle();
      loadTasks();
    }, 400);
    searchInput.addEventListener('input', (e) => debouncedSearch(e.target.value));
  }

  // ── Create task button ───────────────────────────────────────
  document.getElementById('open-create-modal')?.addEventListener('click', openCreateModal);
  document.getElementById('empty-create-btn')?.addEventListener('click', openCreateModal);

  // ── Modal close ──────────────────────────────────────────────
  document.getElementById('modal-close')?.addEventListener('click', () => hideModal('task-modal-overlay'));
  document.getElementById('modal-cancel')?.addEventListener('click', () => hideModal('task-modal-overlay'));

  document.getElementById('delete-modal-close')?.addEventListener('click', () => hideModal('delete-modal-overlay'));
  document.getElementById('delete-cancel')?.addEventListener('click', () => hideModal('delete-modal-overlay'));

  // Close modal on overlay click
  ['task-modal-overlay', 'delete-modal-overlay'].forEach(id => {
    document.getElementById(id)?.addEventListener('click', (e) => {
      if (e.target === e.currentTarget) hideModal(id);
    });
  });

  // Close modal on Escape key
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      hideModal('task-modal-overlay');
      hideModal('delete-modal-overlay');
    }
  });

  // ── Task form submit ─────────────────────────────────────────
  document.getElementById('task-form')?.addEventListener('submit', handleTaskSubmit);

  // ── Delete confirm ───────────────────────────────────────────
  document.getElementById('delete-confirm-btn')?.addEventListener('click', handleDeleteConfirm);

  // ── Logout ───────────────────────────────────────────────────
  document.getElementById('logout-btn')?.addEventListener('click', async () => {
    await logout();
  });

  // ── Sidebar toggle (mobile) ──────────────────────────────────
  const sidebarToggle = document.getElementById('sidebar-toggle');
  const sidebar       = document.getElementById('sidebar');
  sidebarToggle?.addEventListener('click', () => {
    sidebar?.classList.toggle('open');
    const isOpen = sidebar?.classList.contains('open');
    sidebarToggle.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
  });

  updatePageTitle();
}

// ── Format helpers ────────────────────────────────────────────── 

function escHtml(str) {
  const div = document.createElement('div');
  div.appendChild(document.createTextNode(str || ''));
  return div.innerHTML;
}

function capitalize(str) {
  return str ? str.charAt(0).toUpperCase() + str.slice(1) : '';
}

function formatStatus(status) {
  const map = {
    pending: '⏳ Pending', in_progress: '🔄 In Progress',
    completed: '✅ Completed', cancelled: '🚫 Cancelled',
  };
  return map[status] || capitalize(status);
}

function formatDate(dateStr) {
  if (!dateStr) return '';
  const d = new Date(dateStr + 'T00:00:00');
  return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}
