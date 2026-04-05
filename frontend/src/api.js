const API = import.meta.env.VITE_API_BASE || 'http://127.0.0.1:8000'

export function getApiBase() {
  return API.replace(/\/$/, '')
}

export async function loginRequest(email, password) {
  const body = new URLSearchParams()
  body.set('username', email)
  body.set('password', password)
  const r = await fetch(`${getApiBase()}/api/v1/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    body,
  })
  if (!r.ok) {
    const err = await r.json().catch(() => ({}))
    throw new Error(err.detail || r.statusText)
  }
  return r.json()
}

export async function fetchMe(token) {
  const r = await fetch(`${getApiBase()}/api/v1/users/me`, {
    headers: { Authorization: `Bearer ${token}` },
  })
  if (!r.ok) throw new Error('Session invalid')
  return r.json()
}

export async function apiFetch(path, token, options = {}) {
  const { headers: customHeaders = {}, ...rest } = options
  const headers = { Authorization: `Bearer ${token}`, ...customHeaders }
  let body = rest.body
  if (body && typeof body === 'object' && !(body instanceof FormData)) {
    headers['Content-Type'] = 'application/json'
    body = JSON.stringify(body)
  }
  const r = await fetch(`${getApiBase()}${path}`, { ...rest, headers, body })
  if (r.status === 204) return null
  const text = await r.text()
  const data = text ? JSON.parse(text) : null
  if (!r.ok) {
    const msg = data?.detail || r.statusText
    throw new Error(typeof msg === 'string' ? msg : JSON.stringify(msg))
  }
  return data
}
