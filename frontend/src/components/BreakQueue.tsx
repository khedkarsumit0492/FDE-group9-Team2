import { useEffect, useState } from 'react'
import { listBreaks, triageBreak } from '../api/client'
import type { TradeBreak, TriageResult } from '../api/types'
import { TriagePanel } from './TriagePanel'

type LoadState =
  | { kind: 'loading' }
  | { kind: 'ok'; breaks: TradeBreak[] }
  | { kind: 'error'; message: string }

const errorMessage = (err: unknown) => (err instanceof Error ? err.message : String(err))

export function BreakQueue() {
  const [state, setState] = useState<LoadState>({ kind: 'loading' })
  const [triage, setTriage] = useState<Record<string, TriageResult>>({})
  const [triageError, setTriageError] = useState<string | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    listBreaks({ signal: controller.signal })
      .then((breaks) => setState({ kind: 'ok', breaks }))
      .catch((err: unknown) => {
        if (!controller.signal.aborted) setState({ kind: 'error', message: errorMessage(err) })
      })
    return () => controller.abort()
  }, [])

  async function onTriage(breakId: string) {
    setTriageError(null)
    try {
      const result = await triageBreak(breakId)
      setTriage((prev) => ({ ...prev, [breakId]: result }))
    } catch (err) {
      setTriageError(errorMessage(err))
    }
  }

  if (state.kind === 'loading') return <p role="status">Loading breaks…</p>
  if (state.kind === 'error') return <p role="alert">Could not load breaks: {state.message}</p>
  if (state.breaks.length === 0) return <p>No open breaks.</p>

  return (
    <section aria-label="Break queue">
      {triageError && <p role="alert">Triage failed: {triageError}</p>}
      <ul className="breaks">
        {state.breaks.map((b) => (
          <li key={b.break_id}>
            <header>
              <strong>{b.break_id}</strong> · {b.trade_id} · {b.counterparty_id} · settles{' '}
              {b.settlement_date}
            </header>
            <p>{b.description}</p>
            <button type="button" onClick={() => onTriage(b.break_id)}>
              Triage {b.break_id}
            </button>
            {triage[b.break_id] && <TriagePanel result={triage[b.break_id]} />}
          </li>
        ))}
      </ul>
    </section>
  )
}
