import { useState, useEffect, useCallback, useMemo } from 'react'
import { loginRequest, fetchMe, apiFetch } from './api.js'
import { Toaster, toast } from 'sonner'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js'
import { Bar, Pie, Line } from 'react-chartjs-2'

// Register Chart.js components
ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  PointElement,
  LineElement,
  ArcElement,
  Title,
  Tooltip,
  Legend
)

const LS_TOKEN = 'financial_jwt'
const LS_USER = 'financial_user'

function loadStoredSession() {
  try {
    const token = localStorage.getItem(LS_TOKEN)
    const raw = localStorage.getItem(LS_USER)
    const user = raw ? JSON.parse(raw) : null
    return { token, user }
  } catch {
    return { token: null, user: null }
  }
}

// Toast wrapper for consistent notifications
const notify = {
  success: (msg) => toast.success(msg),
  error: (msg) => toast.error(msg),
  info: (msg) => toast.info(msg),
}

export default function App() {
  const [token, setToken] = useState(() => loadStoredSession().token)
  const [user, setUser] = useState(() => loadStoredSession().user)
  const [page, setPage] = useState('dashboard')

  const logout = useCallback(() => {
    localStorage.removeItem(LS_TOKEN)
    localStorage.removeItem(LS_USER)
    setToken(null)
    setUser(null)
    setPage('dashboard')
    notify.info('Logged out successfully')
  }, [])

  const confirmLogout = useCallback(() => {
    if (window.confirm('Are you sure you want to log out?')) {
      logout()
    }
  }, [logout])

  useEffect(() => {
    if (!token) return
    fetchMe(token)
      .then((u) => {
        setUser(u)
        localStorage.setItem(LS_USER, JSON.stringify(u))
      })
      .catch(() => {
        logout()
      })
  }, [token, logout])

  const onLogin = async (email, password) => {
    const data = await loginRequest(email, password)
    localStorage.setItem(LS_TOKEN, data.access_token)
    setToken(data.access_token)
    const u = await fetchMe(data.access_token)
    localStorage.setItem(LS_USER, JSON.stringify(u))
    setUser(u)
    setPage('dashboard')
    notify.success(`Welcome back, ${u.name || u.email}!`)
  }

  if (!token || !user) {
    return (
      <div className="app">
        <Toaster position="top-right" richColors />
        <LoginForm onLogin={onLogin} />
      </div>
    )
  }

  const role = user.role

  return (
    <div className="app">
      <Toaster position="top-right" richColors />
      <header>
        <div className="header-left">
          <strong>Financial API</strong>
          <span className="user-info">
            {user.email}
            <RoleBadge role={role} />
          </span>
        </div>
        <nav>
          <button
            type="button"
            className={page === 'dashboard' ? 'active' : ''}
            onClick={() => setPage('dashboard')}
          >
            Dashboard
          </button>
          <button
            type="button"
            className={page === 'records' ? 'active' : ''}
            onClick={() => setPage('records')}
          >
            Records
          </button>
          <button type="button" onClick={confirmLogout} className="logout-btn">
            Log out
          </button>
        </nav>
      </header>
      {page === 'dashboard' && <Dashboard token={token} />}
      {page === 'records' && <RecordsPage token={token} user={user} />}
    </div>
  )
}

function RoleBadge({ role }) {
  const roleColors = {
    admin: { bg: '#dc2626', text: '#fff' },
    analyst: { bg: '#2563eb', text: '#fff' },
    viewer: { bg: '#16a34a', text: '#fff' },
  }
  const colors = roleColors[role] || roleColors.viewer
  return (
    <span
      className="role-badge"
      style={{
        backgroundColor: colors.bg,
        color: colors.text,
        textTransform: 'uppercase',
      }}
    >
      {role}
    </span>
  )
}

function LoginForm({ onLogin }) {
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [errors, setErrors] = useState({})
  const [isLoading, setIsLoading] = useState(false)

  const validate = () => {
    const newErrors = {}
    if (!email) newErrors.email = 'Email is required'
    else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email))
      newErrors.email = 'Invalid email format'
    if (!password) newErrors.password = 'Password is required'
    else if (password.length < 6)
      newErrors.password = 'Password must be at least 6 characters'
    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const submit = async (e) => {
    e.preventDefault()
    if (!validate()) return

    setIsLoading(true)
    try {
      await onLogin(email, password)
    } catch (err) {
      notify.error(err.message || 'Login failed')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="login-container">
      <div className="card login-card">
        <h1>Financial Management System</h1>
        <form onSubmit={submit}>
          <div className="form-group">
            <label htmlFor="email">Email</label>
            <input
              id="email"
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              autoComplete="username"
              className={errors.email ? 'error' : ''}
            />
            {errors.email && <span className="error-text">{errors.email}</span>}
          </div>
          <div className="form-group">
            <label htmlFor="password">Password</label>
            <input
              id="password"
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              autoComplete="current-password"
              className={errors.password ? 'error' : ''}
            />
            {errors.password && (
              <span className="error-text">{errors.password}</span>
            )}
          </div>
          <button
            type="submit"
            className="btn-primary"
            disabled={isLoading}
          >
            {isLoading ? 'Signing in...' : 'Sign in'}
          </button>
        </form>
        <div className="credentials-help">
          <p>Default credentials:</p>
          <ul>
            <li>
              <strong>Admin:</strong> admin@example.com / admin123
            </li>
            <li>
              <strong>Analyst:</strong> analyst@example.com / analyst123
            </li>
            <li>
              <strong>Viewer:</strong> viewer@example.com / viewer123
            </li>
          </ul>
        </div>
      </div>
    </div>
  )
}

function Dashboard({ token }) {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    setLoading(true)
    apiFetch('/api/v1/dashboard', token)
      .then((d) => {
        setData(d)
        setError('')
      })
      .catch((e) => {
        setError(e.message)
        notify.error('Failed to load dashboard')
      })
      .finally(() => setLoading(false))
  }, [token])

  if (loading) return <DashboardSkeleton />
  if (error) return <div className="card error-card">{error}</div>
  if (!data) return null

  const summary = data.summary || {}
  const monthlyTrend = data.monthly_trend || []
  const incomeByCategory = data.income_by_category || {}
  const expensesByCategory = data.expenses_by_category || {}

  // Chart data preparation
  const incomeExpenseData = {
    labels: ['Income', 'Expenses'],
    datasets: [
      {
        label: 'Amount',
        data: [summary.total_income || 0, summary.total_expenses || 0],
        backgroundColor: ['#16a34a', '#dc2626'],
        borderWidth: 0,
      },
    ],
  }

  const monthlyChartData = {
    labels: monthlyTrend.map((m) => m.month),
    datasets: [
      {
        label: 'Income',
        data: monthlyTrend.map((m) => m.income),
        borderColor: '#16a34a',
        backgroundColor: 'rgba(22, 163, 74, 0.1)',
        fill: true,
        tension: 0.4,
      },
      {
        label: 'Expenses',
        data: monthlyTrend.map((m) => m.expenses),
        borderColor: '#dc2626',
        backgroundColor: 'rgba(220, 38, 38, 0.1)',
        fill: true,
        tension: 0.4,
      },
    ],
  }

  const categoryData = {
    labels: [...Object.keys(incomeByCategory), ...Object.keys(expensesByCategory)],
    datasets: [
      {
        data: [...Object.values(incomeByCategory), ...Object.values(expensesByCategory)],
        backgroundColor: [
          '#16a34a', '#22c55e', '#4ade80', '#86efac',
          '#dc2626', '#ef4444', '#f87171', '#fca5a5',
        ],
        borderWidth: 0,
      },
    ],
  }

  const chartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
      legend: { position: 'bottom' },
    },
  }

  return (
    <div className="dashboard">
      <div className="summary-cards">
        <div className="summary-card income">
          <h3>Total Income</h3>
          <p className="amount">
            ${(summary.total_income || 0).toFixed(2)}
          </p>
        </div>
        <div className="summary-card expense">
          <h3>Total Expenses</h3>
          <p className="amount">
            ${(summary.total_expenses || 0).toFixed(2)}
          </p>
        </div>
        <div className={`summary-card balance ${summary.net_balance >= 0 ? 'positive' : 'negative'}`}>
          <h3>Net Balance</h3>
          <p className="amount">
            ${(summary.net_balance || 0).toFixed(2)}
          </p>
        </div>
      </div>

      <div className="charts-grid">
        <div className="card chart-card">
          <h3>Income vs Expenses</h3>
          <div className="chart-container">
            <Bar data={incomeExpenseData} options={chartOptions} />
          </div>
        </div>
        <div className="card chart-card">
          <h3>Category Distribution</h3>
          <div className="chart-container pie">
            <Pie data={categoryData} options={chartOptions} />
          </div>
        </div>
        <div className="card chart-card wide">
          <h3>Monthly Trend</h3>
          <div className="chart-container line">
            <Line data={monthlyChartData} options={chartOptions} />
          </div>
        </div>
      </div>

      <div className="card">
        <h3>Recent Activity</h3>
        <RecentActivityTable records={data.recent_activity || []} />
      </div>
    </div>
  )
}

function DashboardSkeleton() {
  return (
    <div className="dashboard">
      <div className="summary-cards">
        {[1, 2, 3].map((i) => (
          <div key={i} className="summary-card skeleton">
            <div className="skeleton-title" />
            <div className="skeleton-amount" />
          </div>
        ))}
      </div>
      <div className="charts-grid">
        {[1, 2].map((i) => (
          <div key={i} className="card chart-card skeleton">
            <div className="skeleton-chart" />
          </div>
        ))}
      </div>
    </div>
  )
}

function RecentActivityTable({ records }) {
  if (!records.length) {
    return <p className="muted">No recent activity</p>
  }

  return (
    <table className="recent-table">
      <thead>
        <tr>
          <th>Date</th>
          <th>Type</th>
          <th>Category</th>
          <th>Amount</th>
        </tr>
      </thead>
      <tbody>
        {records.slice(0, 5).map((r) => (
          <tr key={r.id}>
            <td>{r.date}</td>
            <td>
              <span className={`type-badge ${r.type}`}>{r.type}</span>
            </td>
            <td>{r.category}</td>
            <td className={r.type === 'income' ? 'income-text' : 'expense-text'}>
              ${r.amount.toFixed(2)}
            </td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

function RecordsPage({ token, user }) {
  const role = user.role
  const [records, setRecords] = useState([])
  const [total, setTotal] = useState(0)
  const [loading, setLoading] = useState(false)
  const [categories, setCategories] = useState([])

  // Pagination state
  const [currentPage, setCurrentPage] = useState(1)
  const [pageSize, setPageSize] = useState(10)

  // Sorting state
  const [sortField, setSortField] = useState('date')
  const [sortDirection, setSortDirection] = useState('desc')

  // Filter state
  const [filters, setFilters] = useState({
    start_date: '',
    end_date: '',
    type: '',
    category: '',
  })

  // Modal states
  const [editModalOpen, setEditModalOpen] = useState(false)
  const [deleteModalOpen, setDeleteModalOpen] = useState(false)
  const [selectedRecord, setSelectedRecord] = useState(null)

  // Form state
  const [form, setForm] = useState({
    amount: '',
    type: 'expense',
    category: '',
    date: new Date().toISOString().slice(0, 10),
    notes: '',
  })

  const [formErrors, setFormErrors] = useState({})

  // Role-based permissions
  const canCreate = role === 'analyst' || role === 'admin'
  const canEdit = role === 'analyst' || role === 'admin'
  const canDelete = role === 'admin'
  const isViewer = role === 'viewer'

  const loadCategories = useCallback(async () => {
    try {
      const cats = await apiFetch('/api/v1/records/categories', token)
      setCategories(cats || [])
    } catch (e) {
      console.error('Failed to load categories')
    }
  }, [token])

  const load = useCallback(async () => {
    setLoading(true)
    try {
      const q = new URLSearchParams()
      if (filters.start_date) q.set('start_date', filters.start_date)
      if (filters.end_date) q.set('end_date', filters.end_date)
      if (filters.type) q.set('type', filters.type)
      if (filters.category) q.set('category', filters.category)
      q.set('limit', '1000') // Load all for client-side pagination/sorting

      const d = await apiFetch(`/api/v1/records?${q}`, token)
      setRecords(d.records || [])
      setTotal(d.total || 0)
    } catch (e) {
      notify.error('Failed to load records')
    } finally {
      setLoading(false)
    }
  }, [token, filters])

  useEffect(() => {
    load()
    loadCategories()
  }, [load, loadCategories])

  // Client-side sorting
  const sortedRecords = useMemo(() => {
    const sorted = [...records]
    sorted.sort((a, b) => {
      let aVal = a[sortField]
      let bVal = b[sortField]
      if (sortField === 'amount') {
        aVal = parseFloat(aVal)
        bVal = parseFloat(bVal)
      }
      if (aVal < bVal) return sortDirection === 'asc' ? -1 : 1
      if (aVal > bVal) return sortDirection === 'asc' ? 1 : -1
      return 0
    })
    return sorted
  }, [records, sortField, sortDirection])

  // Client-side pagination
  const paginatedRecords = useMemo(() => {
    const start = (currentPage - 1) * pageSize
    return sortedRecords.slice(start, start + pageSize)
  }, [sortedRecords, currentPage, pageSize])

  const totalPages = Math.ceil(sortedRecords.length / pageSize)

  const validateForm = () => {
    const errors = {}
    if (!form.amount || parseFloat(form.amount) <= 0) {
      errors.amount = 'Amount must be greater than 0'
    }
    if (!form.category.trim()) {
      errors.category = 'Category is required'
    }
    if (!form.date) {
      errors.date = 'Date is required'
    }
    setFormErrors(errors)
    return Object.keys(errors).length === 0
  }

  const createRecord = async (e) => {
    e.preventDefault()
    if (!validateForm()) return

    try {
      await apiFetch('/api/v1/records', token, {
        method: 'POST',
        body: {
          amount: Number(form.amount),
          type: form.type,
          category: form.category.trim(),
          date: form.date,
          notes: form.notes || null,
        },
      })
      setForm({ amount: '', type: 'expense', category: '', notes: '', date: new Date().toISOString().slice(0, 10) })
      await load()
      notify.success('Record created successfully')
    } catch (err) {
      notify.error(err.message || 'Failed to create record')
    }
  }

  const openEditModal = (record) => {
    // Analyst can only edit their own records
    if (role === 'analyst' && record.created_by !== user.id) {
      notify.error('You can only edit your own records')
      return
    }
    setSelectedRecord(record)
    setForm({
      amount: record.amount.toString(),
      type: record.type,
      category: record.category,
      date: record.date,
      notes: record.notes || '',
    })
    setFormErrors({})
    setEditModalOpen(true)
  }

  const closeEditModal = () => {
    setEditModalOpen(false)
    setSelectedRecord(null)
    setFormErrors({})
  }

  const updateRecord = async (e) => {
    e.preventDefault()
    if (!validateForm()) return

    try {
      await apiFetch(`/api/v1/records/${selectedRecord.id}`, token, {
        method: 'PUT',
        body: {
          amount: Number(form.amount),
          type: form.type,
          category: form.category.trim(),
          date: form.date,
          notes: form.notes || null,
        },
      })
      closeEditModal()
      await load()
      notify.success('Record updated successfully')
    } catch (err) {
      notify.error(err.message || 'Failed to update record')
    }
  }

  const openDeleteModal = (record) => {
    setSelectedRecord(record)
    setDeleteModalOpen(true)
  }

  const closeDeleteModal = () => {
    setDeleteModalOpen(false)
    setSelectedRecord(null)
  }

  const deleteRecord = async () => {
    try {
      await apiFetch(`/api/v1/records/${selectedRecord.id}`, token, {
        method: 'DELETE',
      })
      closeDeleteModal()
      await load()
      notify.success('Record deleted successfully')
    } catch (err) {
      notify.error(err.message || 'Failed to delete record')
    }
  }

  const handleSort = (field) => {
    if (sortField === field) {
      setSortDirection(sortDirection === 'asc' ? 'desc' : 'asc')
    } else {
      setSortField(field)
      setSortDirection('asc')
    }
    setCurrentPage(1)
  }

  const SortIcon = ({ field }) => {
    if (sortField !== field) return <span className="sort-icon">↕</span>
    return (
      <span className="sort-icon active">
        {sortDirection === 'asc' ? '↑' : '↓'}
      </span>
    )
  }

  return (
    <>
      {canCreate && (
        <div className="card">
          <h2>New Record</h2>
          <form onSubmit={createRecord} className="record-form">
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="amount">Amount</label>
                <input
                  id="amount"
                  type="number"
                  step="0.01"
                  min="0.01"
                  value={form.amount}
                  onChange={(e) => setForm({ ...form, amount: e.target.value })}
                  className={formErrors.amount ? 'error' : ''}
                />
                {formErrors.amount && (
                  <span className="error-text">{formErrors.amount}</span>
                )}
              </div>
              <div className="form-group">
                <label htmlFor="type">Type</label>
                <select
                  id="type"
                  value={form.type}
                  onChange={(e) => setForm({ ...form, type: e.target.value })}
                >
                  <option value="income">Income</option>
                  <option value="expense">Expense</option>
                </select>
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label htmlFor="category">Category</label>
                <input
                  id="category"
                  list="categories"
                  value={form.category}
                  onChange={(e) => setForm({ ...form, category: e.target.value })}
                  className={formErrors.category ? 'error' : ''}
                />
                <datalist id="categories">
                  {categories.map((cat) => (
                    <option key={cat} value={cat} />
                  ))}
                </datalist>
                {formErrors.category && (
                  <span className="error-text">{formErrors.category}</span>
                )}
              </div>
              <div className="form-group">
                <label htmlFor="date">Date</label>
                <input
                  id="date"
                  type="date"
                  value={form.date}
                  onChange={(e) => setForm({ ...form, date: e.target.value })}
                  className={formErrors.date ? 'error' : ''}
                />
                {formErrors.date && (
                  <span className="error-text">{formErrors.date}</span>
                )}
              </div>
            </div>
            <div className="form-group">
              <label htmlFor="notes">Notes</label>
              <textarea
                id="notes"
                rows={2}
                value={form.notes}
                onChange={(e) => setForm({ ...form, notes: e.target.value })}
              />
            </div>
            <button type="submit" className="btn-primary">
              Create Record
            </button>
          </form>
        </div>
      )}

      <div className="card">
        <h2>Records ({total})</h2>

        <div className="filters">
          <div className="filter-group">
            <label>From</label>
            <input
              type="date"
              value={filters.start_date}
              onChange={(e) =>
                setFilters({ ...filters, start_date: e.target.value })
              }
            />
          </div>
          <div className="filter-group">
            <label>To</label>
            <input
              type="date"
              value={filters.end_date}
              onChange={(e) =>
                setFilters({ ...filters, end_date: e.target.value })
              }
            />
          </div>
          <div className="filter-group">
            <label>Type</label>
            <select
              value={filters.type}
              onChange={(e) => setFilters({ ...filters, type: e.target.value })}
            >
              <option value="">All</option>
              <option value="income">Income</option>
              <option value="expense">Expense</option>
            </select>
          </div>
          <div className="filter-group">
            <label>Category</label>
            <select
              value={filters.category}
              onChange={(e) =>
                setFilters({ ...filters, category: e.target.value })
              }
            >
              <option value="">All</option>
              {categories.map((cat) => (
                <option key={cat} value={cat}>
                  {cat}
                </option>
              ))}
            </select>
          </div>
          <button type="button" onClick={load} className="btn-secondary">
            Apply Filters
          </button>
        </div>

        {loading ? (
          <TableSkeleton />
        ) : (
          <>
            <div className="table-container">
              <table className="records-table">
                <thead>
                  <tr>
                    <th>ID</th>
                    <th onClick={() => handleSort('date')} className="sortable">
                      Date <SortIcon field="date" />
                    </th>
                    <th>Type</th>
                    <th>Category</th>
                    <th onClick={() => handleSort('amount')} className="sortable">
                      Amount <SortIcon field="amount" />
                    </th>
                    <th>Created By</th>
                    {(canEdit || canDelete) && <th>Actions</th>}
                  </tr>
                </thead>
                <tbody>
                  {paginatedRecords.map((r) => {
                    const canEditThis =
                      role === 'admin' ||
                      (role === 'analyst' && r.created_by === user.id)
                    return (
                      <tr key={r.id}>
                        <td>{r.id}</td>
                        <td>{r.date}</td>
                        <td>
                          <span className={`type-badge ${r.type}`}>
                            {r.type}
                          </span>
                        </td>
                        <td>{r.category}</td>
                        <td
                          className={
                            r.type === 'income' ? 'income-text' : 'expense-text'
                          }
                        >
                          ${parseFloat(r.amount).toFixed(2)}
                        </td>
                        <td>{r.created_by}</td>
                        {(canEdit || canDelete) && (
                          <td className="actions">
                            {canEditThis && (
                              <button
                                onClick={() => openEditModal(r)}
                                className="btn-icon edit"
                                title="Edit"
                              >
                                ✏️
                              </button>
                            )}
                            {canDelete && (
                              <button
                                onClick={() => openDeleteModal(r)}
                                className="btn-icon delete"
                                title="Delete"
                              >
                                🗑️
                              </button>
                            )}
                          </td>
                        )}
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>

            <div className="pagination">
              <div className="pagination-info">
                Showing {(currentPage - 1) * pageSize + 1} to{' '}
                {Math.min(currentPage * pageSize, sortedRecords.length)} of{' '}
                {sortedRecords.length} records
              </div>
              <div className="pagination-controls">
                <button
                  onClick={() => setCurrentPage(1)}
                  disabled={currentPage === 1}
                >
                  First
                </button>
                <button
                  onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                  disabled={currentPage === 1}
                >
                  Previous
                </button>
                <span className="page-info">
                  Page {currentPage} of {totalPages}
                </span>
                <button
                  onClick={() =>
                    setCurrentPage((p) => Math.min(totalPages, p + 1))
                  }
                  disabled={currentPage === totalPages || totalPages === 0}
                >
                  Next
                </button>
                <button
                  onClick={() => setCurrentPage(totalPages)}
                  disabled={currentPage === totalPages || totalPages === 0}
                >
                  Last
                </button>
              </div>
              <select
                value={pageSize}
                onChange={(e) => {
                  setPageSize(Number(e.target.value))
                  setCurrentPage(1)
                }}
                className="page-size"
              >
                <option value={5}>5 per page</option>
                <option value={10}>10 per page</option>
                <option value={25}>25 per page</option>
                <option value={50}>50 per page</option>
              </select>
            </div>
          </>
        )}
      </div>

      {/* Edit Modal */}
      {editModalOpen && (
        <Modal
          title={isViewer ? 'View Record' : 'Edit Record'}
          onClose={closeEditModal}
        >
          <form onSubmit={updateRecord}>
            <div className="form-row">
              <div className="form-group">
                <label>Amount</label>
                <input
                  type="number"
                  step="0.01"
                  value={form.amount}
                  onChange={(e) =>
                    !isViewer && setForm({ ...form, amount: e.target.value })
                  }
                  disabled={isViewer}
                  className={formErrors.amount ? 'error' : ''}
                />
                {formErrors.amount && (
                  <span className="error-text">{formErrors.amount}</span>
                )}
              </div>
              <div className="form-group">
                <label>Type</label>
                <select
                  value={form.type}
                  onChange={(e) =>
                    !isViewer && setForm({ ...form, type: e.target.value })
                  }
                  disabled={isViewer}
                >
                  <option value="income">Income</option>
                  <option value="expense">Expense</option>
                </select>
              </div>
            </div>
            <div className="form-row">
              <div className="form-group">
                <label>Category</label>
                <input
                  value={form.category}
                  onChange={(e) =>
                    !isViewer && setForm({ ...form, category: e.target.value })
                  }
                  disabled={isViewer}
                  className={formErrors.category ? 'error' : ''}
                />
                {formErrors.category && (
                  <span className="error-text">{formErrors.category}</span>
                )}
              </div>
              <div className="form-group">
                <label>Date</label>
                <input
                  type="date"
                  value={form.date}
                  onChange={(e) =>
                    !isViewer && setForm({ ...form, date: e.target.value })
                  }
                  disabled={isViewer}
                  className={formErrors.date ? 'error' : ''}
                />
                {formErrors.date && (
                  <span className="error-text">{formErrors.date}</span>
                )}
              </div>
            </div>
            <div className="form-group">
              <label>Notes</label>
              <textarea
                rows={3}
                value={form.notes}
                onChange={(e) =>
                  !isViewer && setForm({ ...form, notes: e.target.value })
                }
                disabled={isViewer}
              />
            </div>
            <div className="modal-actions">
              <button type="button" onClick={closeEditModal} className="btn-secondary">
                {isViewer ? 'Close' : 'Cancel'}
              </button>
              {!isViewer && (
                <button type="submit" className="btn-primary">
                  Save Changes
                </button>
              )}
            </div>
          </form>
        </Modal>
      )}

      {/* Delete Modal */}
      {deleteModalOpen && (
        <Modal title="Confirm Delete" onClose={closeDeleteModal}>
          <p>Are you sure you want to delete this record?</p>
          {selectedRecord && (
            <div className="delete-preview">
              <p>
                <strong>ID:</strong> {selectedRecord.id}
              </p>
              <p>
                <strong>Category:</strong> {selectedRecord.category}
              </p>
              <p>
                <strong>Amount:</strong> ${parseFloat(selectedRecord.amount).toFixed(2)}
              </p>
              <p>
                <strong>Date:</strong> {selectedRecord.date}
              </p>
            </div>
          )}
          <div className="modal-actions">
            <button onClick={closeDeleteModal} className="btn-secondary">
              Cancel
            </button>
            <button onClick={deleteRecord} className="btn-danger">
              Delete
            </button>
          </div>
        </Modal>
      )}
    </>
  )
}

function Modal({ title, children, onClose }) {
  useEffect(() => {
    const handleEscape = (e) => {
      if (e.key === 'Escape') onClose()
    }
    document.addEventListener('keydown', handleEscape)
    return () => document.removeEventListener('keydown', handleEscape)
  }, [onClose])

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div className="modal" onClick={(e) => e.stopPropagation()}>
        <div className="modal-header">
          <h3>{title}</h3>
          <button onClick={onClose} className="modal-close">
            ×
          </button>
        </div>
        <div className="modal-body">{children}</div>
      </div>
    </div>
  )
}

function TableSkeleton() {
  return (
    <div className="skeleton-table">
      {[1, 2, 3, 4, 5].map((i) => (
        <div key={i} className="skeleton-row">
          <div className="skeleton-cell" />
          <div className="skeleton-cell" />
          <div className="skeleton-cell" />
          <div className="skeleton-cell" />
          <div className="skeleton-cell" />
        </div>
      ))}
    </div>
  )
}
