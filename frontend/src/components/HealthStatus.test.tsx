import { render, screen } from '@testing-library/react'
import { vi } from 'vitest'
import { HealthStatus } from './HealthStatus'

describe('HealthStatus', () => {
  it('shows backend status when the API responds', async () => {
    const fetchMock = vi
      .spyOn(globalThis, 'fetch')
      .mockResolvedValue(Response.json({ status: 'ok', version: '0.1.0' }))

    render(<HealthStatus />)

    expect(screen.getByText('Checking backend…')).toBeInTheDocument()
    expect(await screen.findByText('Backend ok (v0.1.0)')).toBeInTheDocument()
    expect(fetchMock).toHaveBeenCalledWith('/api/health', expect.anything())
  })

  it('shows an error when the API fails', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(null, { status: 500 }))

    render(<HealthStatus />)

    expect(await screen.findByRole('alert')).toHaveTextContent('GET /health failed: 500')
  })
})
