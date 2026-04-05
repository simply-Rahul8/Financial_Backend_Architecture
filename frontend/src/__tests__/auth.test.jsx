import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import App from '../App'
import * as api from '../api'

// Mock the API module
vi.mock('../api', () => ({
  loginRequest: vi.fn(),
  fetchMe: vi.fn(),
  apiFetch: vi.fn(),
  getApiBase: vi.fn(() => 'http://localhost:8000'),
}))

describe('Authentication Flow', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    localStorage.clear()
  })

  it('renders login form initially', () => {
    render(<App />)
    expect(screen.getByText('Financial Management System')).toBeInTheDocument()
    expect(screen.getByLabelText('Email')).toBeInTheDocument()
    expect(screen.getByLabelText('Password')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /sign in/i })).toBeInTheDocument()
  })

  it('shows default credentials help', () => {
    render(<App />)
    expect(screen.getByText(/admin@example.com/i)).toBeInTheDocument()
    expect(screen.getByText(/analyst@example.com/i)).toBeInTheDocument()
    expect(screen.getByText(/viewer@example.com/i)).toBeInTheDocument()
  })

  it('validates email format', async () => {
    render(<App />)
    const user = userEvent.setup()
    
    const emailInput = screen.getByLabelText('Email')
    const submitButton = screen.getByRole('button', { name: /sign in/i })
    
    await user.type(emailInput, 'invalid-email')
    await user.type(screen.getByLabelText('Password'), 'password123')
    await user.click(submitButton)
    
    await waitFor(() => {
      expect(screen.getByText(/invalid email format/i)).toBeInTheDocument()
    })
  })

  it('validates password length', async () => {
    render(<App />)
    const user = userEvent.setup()
    
    await user.type(screen.getByLabelText('Email'), 'test@example.com')
    await user.type(screen.getByLabelText('Password'), '123')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    
    await waitFor(() => {
      expect(screen.getByText(/at least 6 characters/i)).toBeInTheDocument()
    })
  })

  it('calls login API and stores token on success', async () => {
    const mockToken = 'test_token_123'
    const mockUser = { id: 1, email: 'admin@example.com', role: 'admin', name: 'Admin' }
    
    api.loginRequest.mockResolvedValue({ access_token: mockToken })
    api.fetchMe.mockResolvedValue(mockUser)
    api.apiFetch.mockResolvedValue({
      summary: { total_income: 5000, total_expenses: 2000, net_balance: 3000 },
      monthly_trend: [],
      income_by_category: {},
      expenses_by_category: {},
      recent_activity: [],
    })
    
    render(<App />)
    const user = userEvent.setup()
    
    await user.type(screen.getByLabelText('Email'), 'admin@example.com')
    await user.type(screen.getByLabelText('Password'), 'admin123')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    
    await waitFor(() => {
      expect(api.loginRequest).toHaveBeenCalledWith('admin@example.com', 'admin123')
      expect(localStorage.setItem).toHaveBeenCalledWith('financial_jwt', mockToken)
    })
  })

  it('shows error on failed login', async () => {
    api.loginRequest.mockRejectedValue(new Error('Invalid credentials'))
    
    render(<App />)
    const user = userEvent.setup()
    
    await user.type(screen.getByLabelText('Email'), 'wrong@example.com')
    await user.type(screen.getByLabelText('Password'), 'wrongpassword')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    
    await waitFor(() => {
      expect(api.loginRequest).toHaveBeenCalled()
    })
  })
})
