import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { loginRequest, fetchMe, apiFetch, getApiBase } from '../api'

describe('API Module', () => {
  const originalFetch = global.fetch
  
  beforeEach(() => {
    global.fetch = vi.fn()
  })
  
  afterEach(() => {
    global.fetch = originalFetch
  })

  describe('getApiBase', () => {
    it('returns default API base URL', () => {
      // Mock import.meta.env
      vi.stubGlobal('import', { meta: { env: { VITE_API_BASE: undefined } } })
      expect(getApiBase()).toBe('http://127.0.0.1:8000')
    })
    
    it('removes trailing slash from URL', () => {
      vi.stubGlobal('import', { meta: { env: { VITE_API_BASE: 'http://api.example.com/' } } })
      expect(getApiBase()).toBe('http://api.example.com')
    })
  })

  describe('loginRequest', () => {
    it('sends POST request with correct headers', async () => {
      const mockResponse = {
        ok: true,
        json: vi.fn().mockResolvedValue({ access_token: 'test_token' }),
      }
      global.fetch.mockResolvedValue(mockResponse)
      
      const result = await loginRequest('user@example.com', 'password123')
      
      expect(global.fetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/v1/auth/login'),
        expect.objectContaining({
          method: 'POST',
          headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
          body: expect.any(URLSearchParams),
        })
      )
      expect(result).toEqual({ access_token: 'test_token' })
    })
    
    it('throws error on failed login', async () => {
      const mockResponse = {
        ok: false,
        statusText: 'Unauthorized',
        json: vi.fn().mockResolvedValue({ detail: 'Invalid credentials' }),
      }
      global.fetch.mockResolvedValue(mockResponse)
      
      await expect(loginRequest('user@example.com', 'wrong')).rejects.toThrow('Invalid credentials')
    })
    
    it('throws generic error when no detail provided', async () => {
      const mockResponse = {
        ok: false,
        statusText: 'Server Error',
        json: vi.fn().mockRejectedValue(new Error('Parse error')),
      }
      global.fetch.mockResolvedValue(mockResponse)
      
      await expect(loginRequest('user@example.com', 'pass')).rejects.toThrow('Server Error')
    })
  })

  describe('fetchMe', () => {
    it('sends GET request with authorization header', async () => {
      const mockResponse = {
        ok: true,
        json: vi.fn().mockResolvedValue({ id: 1, email: 'user@example.com', role: 'admin' }),
      }
      global.fetch.mockResolvedValue(mockResponse)
      
      const result = await fetchMe('test_token')
      
      expect(global.fetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/v1/users/me'),
        expect.objectContaining({
          headers: { Authorization: 'Bearer test_token' },
        })
      )
      expect(result).toEqual({ id: 1, email: 'user@example.com', role: 'admin' })
    })
    
    it('throws error on failed request', async () => {
      const mockResponse = {
        ok: false,
        statusText: 'Unauthorized',
      }
      global.fetch.mockResolvedValue(mockResponse)
      
      await expect(fetchMe('invalid_token')).rejects.toThrow('Session invalid')
    })
  })

  describe('apiFetch', () => {
    it('sends GET request with authorization', async () => {
      const mockResponse = {
        status: 200,
        ok: true,
        text: vi.fn().mockResolvedValue('{"records": [], "total": 0}'),
      }
      global.fetch.mockResolvedValue(mockResponse)
      
      const result = await apiFetch('/api/v1/records', 'token123')
      
      expect(global.fetch).toHaveBeenCalledWith(
        expect.stringContaining('/api/v1/records'),
        expect.objectContaining({
          headers: { Authorization: 'Bearer token123' },
        })
      )
      expect(result).toEqual({ records: [], total: 0 })
    })
    
    it('sends POST request with JSON body', async () => {
      const mockResponse = {
        status: 201,
        ok: true,
        text: vi.fn().mockResolvedValue('{"id": 1}'),
      }
      global.fetch.mockResolvedValue(mockResponse)
      
      const body = { amount: 100, type: 'expense' }
      await apiFetch('/api/v1/records', 'token123', { method: 'POST', body })
      
      const callArgs = global.fetch.mock.calls[0][1]
      expect(callArgs.method).toBe('POST')
      expect(callArgs.headers['Content-Type']).toBe('application/json')
      expect(callArgs.body).toBe(JSON.stringify(body))
    })
    
    it('returns null for 204 No Content', async () => {
      const mockResponse = {
        status: 204,
        ok: true,
        text: vi.fn().mockResolvedValue(''),
      }
      global.fetch.mockResolvedValue(mockResponse)
      
      const result = await apiFetch('/api/v1/records/1', 'token', { method: 'DELETE' })
      
      expect(result).toBeNull()
    })
    
    it('throws error with detail on failure', async () => {
      const mockResponse = {
        status: 400,
        ok: false,
        text: vi.fn().mockResolvedValue('{"detail": "Invalid input"}'),
      }
      global.fetch.mockResolvedValue(mockResponse)
      
      await expect(apiFetch('/api/v1/records', 'token', { method: 'POST', body: {} }))
        .rejects.toThrow('Invalid input')
    })
    
    it('throws stringified error for complex error objects', async () => {
      const errorDetail = { field: 'amount', message: 'Must be positive' }
      const mockResponse = {
        status: 422,
        ok: false,
        text: vi.fn().mockResolvedValue(JSON.stringify({ detail: errorDetail })),
      }
      global.fetch.mockResolvedValue(mockResponse)
      
      await expect(apiFetch('/api/v1/records', 'token', { method: 'POST', body: {} }))
        .rejects.toThrow(JSON.stringify(errorDetail))
    })
  })
})
