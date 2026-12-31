import { BreakQueue } from './components/BreakQueue'
import { HealthStatus } from './components/HealthStatus'

export default function App() {
  return (
    <main className="app">
      <h1>Settlement Desk Copilot</h1>
      <p className="muted">Northbridge Securities · settlement operations console</p>
      <HealthStatus />
      <BreakQueue />
    </main>
  )
}
