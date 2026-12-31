import type { TradeBreak, TriageResult } from '../api/types'

export const sampleBreak: TradeBreak = {
  break_id: 'BRK-0001',
  trade_id: 'TRD-1001',
  counterparty_id: 'CP-001',
  settlement_date: '2026-12-31',
  description: 'Counterparty SSI differs from ours.',
  reported_type: 'ssi_mismatch',
}

export const sampleTriage: TriageResult = {
  break_type: 'ssi_mismatch',
  severity: 'medium',
  missing_fields: [],
  next_step: 'Compare SSI with counterparty instruction; draft email for approval.',
  confidence: 0.7,
  engine: 'rules',
}
