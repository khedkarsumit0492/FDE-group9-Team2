import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { vi } from 'vitest'
import { sampleBreak, sampleTriage } from '../test/fixtures'
import { BreakQueue } from './BreakQueue'

describe('BreakQueue', () => {
  it('lists breaks and shows triage after clicking the button', async () => {
    const fetchMock = vi
      .spyOn(globalThis, 'fetch')
      .mockResolvedValueOnce(Response.json([sampleBreak]))
      .mockResolvedValueOnce(Response.json(sampleTriage))

    render(<BreakQueue />)

    expect(await screen.findByText(sampleBreak.description)).toBeInTheDocument()

    await userEvent.click(screen.getByRole('button', { name: 'Triage BRK-0001' }))

    expect(await screen.findByLabelText('Triage result')).toHaveTextContent('ssi_mismatch')
    expect(fetchMock).toHaveBeenLastCalledWith(
      '/api/breaks/BRK-0001/triage',
      expect.objectContaining({ method: 'POST' }),
    )
  })

  it('shows an error when breaks cannot be loaded', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(null, { status: 503 }))

    render(<BreakQueue />)

    expect(await screen.findByRole('alert')).toHaveTextContent('GET /breaks failed: 503')
  })

  it('shows an empty state', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(Response.json([]))

    render(<BreakQueue />)

    expect(await screen.findByText('No open breaks.')).toBeInTheDocument()
  })
})
