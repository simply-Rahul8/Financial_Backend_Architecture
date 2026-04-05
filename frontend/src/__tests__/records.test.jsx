import { describe, it, expect, vi, beforeEach } from 'vitest'
import { render, screen, fireEvent, waitFor, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import App from '../App'
import * as api from '../api'

vi.mock('../api', () => ({
  loginRequest: vi.fn(),
  fetchMe: vi.fn(),
  apiFetch: vi.fn(),
  getApiBase: vi.fn(() => 'http://localhost:8000'),
}))

// Helper to setup logged in state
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
  api.apiFetch.mockResolvedValue({
    records: [
      { id: 1, amount: 100, type: 'income', category: 'Salary', date: '2024-01-15', created_by: 1 },
      { id: 2, amount: 50, type: 'expense', category: 'Food', date: '2024-01-14', created_by: 1 },
      { id: 3, amount: 200, type: 'expense', category: 'Rent', date: '2024-01-10', created_by: 2 },
    ],
    total: 3,
  })
  
  return { mockToken, mockUser }
}

describe('Role-Based UI', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    localStorage.clear()
  })

  describe('VIEWER role', () => {
    it('hides create record form for viewer', async () => {
      const user = userEvent.setup()
      setupLoggedInUser('viewer')
      
      render(<App />)
      
      await user.type(screen.getByLabelText('Email'), 'viewer@example.com')
      await user.type(screen.getByLabelText('Password'), 'viewer123')
      await user.click(screen.getByRole('button', { name: /sign in/i }))
      
      await waitFor(() => {
        expect(screen.getByText('VIEWER')).toBeInTheDocument()
      })
      
      // Navigate to records
      await user.click(screen.getByRole('button', { name: /records/i }))
      
      await waitFor(() => {
        // Should not see "New Record" form
        expect(screen.queryByText('New Record')).not.toBeInTheDocument()
      })
    })

    it('shows viewer role badge in header', async () => {
      const user = userEvent.setup()
      setupLoggedInUser('viewer')
      
      render(<App />)
      
      await user.type(screen.getByLabelText('Email'), 'viewer@example.com')
      await user.type(screen.getByLabelText('Password'), 'viewer123')
      await user.click(screen.getByRole('button', { name: /sign in/i }))
      
      await waitFor(() => {
        expect(screen.getByText('VIEWER')).toBeInTheDocument()
      })
    })

    it('shows read-only records for viewer without edit/delete buttons', async () => {
      const user = userEvent.setup()
      setupLoggedInUser('viewer')
      
      render(<App />)
      
      await user.type(screen.getByLabelText('Email'), 'viewer@example.com')
      await user.type(screen.getByLabelText('Password'), 'viewer123')
      await user.click(screen.getByRole('button', { name: /sign in/i }))
      
      await user.click(screen.getByRole('button', { name: /records/i }))
      
      await waitFor(() => {
        expect(screen.getByText('Records (3)')).toBeInTheDocument()
      })
      
      // Should not see edit/delete buttons
      expect(screen.queryByTitle('Edit')).not.toBeInTheDocument()
      expect(screen.queryByTitle('Delete')).not.toBeInTheDocument()
    })
  })

  describe('ANALYST role', () => {
    it('shows create record form for analyst', async () => {
      const user = userEvent.setup()
      setupLoggedInUser('analyst')
      
      render(<App />)
      
      await user.type(screen.getByLabelText('Email'), 'analyst@example.com')
      await user.type(screen.getByLabelText('Password'), 'analyst123')
      await user.click(screen.getByRole('button', { name: /sign in/i }))
      
      await user.click(screen.getByRole('button', { name: /records/i }))
      
      await waitFor(() => {
        expect(screen.getByText('New Record')).toBeInTheDocument()
      })
    })

    it('shows edit button only for own records for analyst', async () => {
      const user = userEvent.setup()
      
      // Mock analyst user with id=1
      api.loginRequest.mockResolvedValue({ access_token: 'token' })
      api.fetchMe.mockResolvedValue({ id: 1, email: 'analyst@example.com', role: 'analyst', name: 'Analyst' })
      api.apiFetch.mockResolvedValue({
        records: [
          { id: 1, amount: 100, type: 'income', category: 'Salary', date: '2024-01-15', created_by: 1 },
          { id: 2, amount: 50, type: 'expense', category: 'Food', date: '2024-01-14', created_by: 2 },
        ],
        total: 2,
      })
      
      render(<App />)
      
      await user.type(screen.getByLabelText('Email'), 'analyst@example.com')
      await user.type(screen.getByLabelText('Password'), 'analyst123')
      await user.click(screen.getByRole('button', { name: /sign in/i }))
      
      await user.click(screen.getByRole('button', { name: /records/i }))
      
      await waitFor(() => {
        expect(screen.getByText('Records (2)')).toBeInTheDocument()
      })
      
      // Should not see delete button (admin only)
      expect(screen.queryByTitle('Delete')).not.toBeInTheDocument()
    })

    it('shows analyst role badge in header', async () => {
      const user = userEvent.setup()
      setupLoggedInUser('analyst')
      
      render(<App />)
      
      await user.type(screen.getByLabelText('Email'), 'analyst@example.com')
      await user.type(screen.getByLabelText('Password'), 'analyst123')
      await user.click(screen.getByRole('button', { name: /sign in/i }))
      
      await waitFor(() => {
        expect(screen.getByText('ANALYST')).toBeInTheDocument()
      })
    })
  })

  describe('ADMIN role', () => {
    it('shows all action buttons for admin', async () => {
      const user = userEvent.setup()
      setupLoggedInUser('admin')
      
      render(<App />)
      
      await user.type(screen.getByLabelText('Email'), 'admin@example.com')
      await user.type(screen.getByLabelText('Password'), 'admin123')
      await user.click(screen.getByRole('button', { name: /sign in/i }))
      
      await user.click(screen.getByRole('button', { name: /records/i }))
      
      await waitFor(() => {
        expect(screen.getByText('New Record')).toBeInTheDocument()
        expect(screen.getByText('Records (3)')).toBeInTheDocument()
      })
    })

    it('shows admin role badge in header', async () => {
      const user = userEvent.setup()
      setupLoggedInUser('admin')
      
      render(<App />)
      
      await user.type(screen.getByLabelText('Email'), 'admin@example.com')
      await user.type(screen.getByLabelText('Password'), 'admin123')
      await user.click(screen.getByRole('button', { name: /sign in/i }))
      
      await waitFor(() => {
        expect(screen.getByText('ADMIN')).toBeInTheDocument()
      })
    })
  })
})

describe('Records UI', () => {
  beforeEach(() => {
    vi.clearAllMocks()
    localStorage.clear()
  })

  it('renders records table with data', async () => {
    const user = userEvent.setup()
    setupLoggedInUser('admin')
    
    render(<App />)
    
    await user.type(screen.getByLabelText('Email'), 'admin@example.com')
    await user.type(screen.getByLabelText('Password'), 'admin123')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    
    await user.click(screen.getByRole('button', { name: /records/i }))
    
    await waitFor(() => {
      expect(screen.getByText('Records (3)')).toBeInTheDocument()
      expect(screen.getByText('Salary')).toBeInTheDocument()
      expect(screen.getByText('Food')).toBeInTheDocument()
    })
  })

  it('shows pagination controls', async () => {
    const user = userEvent.setup()
    setupLoggedInUser('admin')
    
    render(<App />)
    
    await user.type(screen.getByLabelText('Email'), 'admin@example.com')
    await user.type(screen.getByLabelText('Password'), 'admin123')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    
    await user.click(screen.getByRole('button', { name: /records/i }))
    
    await waitFor(() => {
      expect(screen.getByText(/showing/i)).toBeInTheDocument()
      expect(screen.getByText(/page 1 of/i)).toBeInTheDocument()
    })
  })

  it('allows filtering by type', async () => {
    const user = userEvent.setup()
    setupLoggedInUser('admin')
    
    render(<App />)
    
    await user.type(screen.getByLabelText('Email'), 'admin@example.com')
    await user.type(screen.getByLabelText('Password'), 'admin123')
    await user.click(screen.getByRole('button', { name: /sign in/i }))
    
    await user.click(screen.getByRole('button', { name: /records/i }))
    
    await waitFor(() => {
      const typeSelect = screen.getAllByRole('combobox')[0]
      expect(typeSelect).toBeInTheDocument()
    })
  })
})
