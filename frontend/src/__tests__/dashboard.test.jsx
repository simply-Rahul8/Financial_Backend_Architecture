import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import App from '../App'
import * as api from '../api'

vi.mock('../api', () => ({
  loginRequest: vi.fn(),
  fetchMe: vi.fn(),
  apiFetch: vi.fn(),
  getApiBase: vi.fn(() => 'http://localhost:8000'),
}))

const setupLoggedInUser = (role = 'admin') => {
  const mockToken = 'test_token'
  const mockUser = { 
    id: 1, 
    email: `${role}@example.com`, 
    role: role, 
    name: role.charAt(0).toUpperCase() + role.slice(1)
  }
  
  api.loginRequest.mockResolvedValue({ access_token: mockToken })
  api.fetchMe.mockResolvedValue(mockUser)
  api.apiFetch.mockImplementation((path) => {
    if (path === '/api/v1/dashboard') {
      return Promise.resolve({
        summary: { total_income: 7000, total_expenses: 3000, net_balance: 4000 },
        monthly_trend: [
          { month: '2024-01', income: 5000, expenses: 2000 },
          { month: '2024-02', income: 2000, expenses: 1000 },
        ],
        income_by_category: { Salary: 5000, Freelance: 2000 },
        expenses_by_category: { Rent: 1500, Food: 800, Utilities: 700 },
        recent_activity: [
          { id: 1, amount: 2000, type: 'income', category: 'Freelance', date: '2024-02-01' },
          { id: 2, amount: 150, type: 'expense', category: 'Utilities', date: '2024-01-28' },
        ],
      })
    }
    return Promise.resolve({})
  })
  
  return { mockToken, mockUser }
}

describe('Dashboard UI', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    localStorage.clear()
  })

  it('renders summary cards with correct values', async () => {
    const user = userEvent.setup()
    setupLoggedInUser('admin')
    
    render(<App />)
    
    await user.type(screen.getByLabelText('Email'), 'admin@example.com')
    await user.type(screen.getByLabelText('Password'), 'admin123')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    
    await waitFor(() => {
      expect(screen.getByText('Total Income')).toBeInTheDocument()
      expect(screen.getByText('$7,000.00')).toBeInTheDocument()
      expect(screen.getByText('Total Expenses')).toBeInTheDocument()
      expect(screen.getByText('Net Balance')).toBeInTheDocument()
    })
  })

  it('shows loading state initially', async () => {
    const user = userEvent.setup()
    setupLoggedInUser('admin')
    
    render(<App />)
    
    await user.type(screen.getByLabelText('Email'), 'admin@example.com')
    await user.type(screen.getByLabelText('Password'), 'admin123')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    
    // Initially shows skeleton loading state
    await waitFor(() => {
      // Dashboard skeleton elements
      expect(document.querySelector('.skeleton')).toBeInTheDocument()
    })
  })

  it('renders recent activity table', async () => {
    const user = userEvent.setup()
    setupLoggedInUser('admin')
    
    render(<App />)
    
    await user.type(screen.getByLabelText('Email'), 'admin@example.com')
    await user.type(screen.getByLabelText('Password'), 'admin123')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    
    await waitFor(() => {
      expect(screen.getByText('Recent Activity')).toBeInTheDocument()
      expect(screen.getByText('Freelance')).toBeInTheDocument()
      expect(screen.getByText('Utilities')).toBeInTheDocument()
    })
  })

  it('renders chart sections', async () => {
    const user = userEvent.setup()
    setupLoggedInUser('admin')
    
    render(<App />)
    
    await user.type(screen.getByLabelText('Email'), 'admin@example.com')
    await user.type(screen.getByLabelText('Password'), 'admin123')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    
    await waitFor(() => {
      expect(screen.getByText('Income vs Expenses')).toBeInTheDocument()
      expect(screen.getByText('Category Distribution')).toBeInTheDocument()
      expect(screen.getByText('Monthly Trend')).toBeInTheDocument()
    })
  })
})

describe('Dashboard Error Handling', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    localStorage.clear()
  })

  it('shows error state when dashboard API fails', async () => {
    const user = userEvent.setup()
    
    api.loginRequest.mockResolvedValue({ access_token: 'token' })
    api.fetchMe.mockResolvedValue({ id: 1, email: 'admin@example.com', role: 'admin', name: 'Admin' })
    api.apiFetch.mockRejectedValue(new Error('Failed to load dashboard'))
    
    render(<App />)
    
    await user.type(screen.getByLabelText('Email'), 'admin@example.com')
    await user.type(screen.getByLabelText('Password'), 'admin123')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    
    await waitFor(() => {
      // Should show error card
      expect(document.querySelector('.error-card')).toBeInTheDocument()
    })
  })
})
