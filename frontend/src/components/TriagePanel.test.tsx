import { render, screen } from '@testing-library/react'
import { sampleTriage } from '../test/fixtures'
import { TriagePanel } from './TriagePanel'

describe('TriagePanel', () => {
  it('renders the structured triage result', () => {
    render(<TriagePanel result={sampleTriage} />)

    expect(screen.getByText('ssi_mismatch')).toBeInTheDocument()
    expect(screen.getByText('70%')).toBeInTheDocument()
    expect(screen.queryByText('Missing fields')).not.toBeInTheDocument()
  })

  it('lists missing fields when present', () => {
    render(<TriagePanel result={{ ...sampleTriage, missing_fields: ['isin', 'quantity'] }} />)

    expect(screen.getByText('isin, quantity')).toBeInTheDocument()
  })
})
