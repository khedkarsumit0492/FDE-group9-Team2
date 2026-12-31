// Mirrors backend/src/sdc/domain/models.py. Keep in sync when the API changes.

export type BreakType =
  | 'ssi_mismatch'
  | 'allocation'
  | 'price_quantity_mismatch'
  | 'unmatched_confirmation'
  | 'corporate_action'
  | 'insufficient_securities'
  | 'unknown'

export type Severity = 'low' | 'medium' | 'high' | 'critical'

export interface TradeBreak {
  break_id: string
  trade_id: string
  counterparty_id: string
  settlement_date: string
  description: string
  reported_type: BreakType | null
}

export interface TriageResult {
  break_type: BreakType
  severity: Severity
  missing_fields: string[]
  next_step: string
  confidence: number
  engine: string
}

export interface HealthResponse {
  status: string
  version: string
}
