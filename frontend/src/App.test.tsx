import { render, screen } from '@testing-library/react'
import { vi } from 'vitest'
import App from './App'

describe('App', () => {
  it('renders the console heading', () => {
    vi.spyOn(globalThis, 'fetch').mockImplementation(() => new Promise(() => {}))

    render(<App />)

    expect(screen.getByRole('heading', { name: 'Settlement Desk Copilot' })).toBeInTheDocument()
  })
})
