import type { TriageResult } from '../api/types'

export function TriagePanel({ result }: { result: TriageResult }) {
  return (
    <section aria-label="Triage result" className="triage">
      <dl>
        <dt>Break type</dt>
        <dd>{result.break_type}</dd>
        <dt>Severity</dt>
        <dd>{result.severity}</dd>
        <dt>Confidence</dt>
        <dd>{Math.round(result.confidence * 100)}%</dd>
        <dt>Next step</dt>
        <dd>{result.next_step}</dd>
        {result.missing_fields.length > 0 && (
          <>
            <dt>Missing fields</dt>
            <dd>{result.missing_fields.join(', ')}</dd>
          </>
        )}
      </dl>
      <p className="muted">
        Suggested by <code>{result.engine}</code>. An analyst must approve any action.
      </p>
    </section>
  )
}
