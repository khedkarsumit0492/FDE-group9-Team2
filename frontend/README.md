# SDC Ops console (frontend)

React 19 · TypeScript · Vite · Vitest + Testing Library · oxlint.

```bash
npm install
npm run dev        # http://localhost:5173, proxies /api to the backend on :8000
npm test           # run tests once (npm run test:watch while developing)
npm run lint && npm run typecheck
npm run build
```

- `src/api/` – typed client and types mirroring the backend models
- `src/components/` – UI components, tests co-located as `*.test.tsx`
- `src/test/` – test setup and shared fixtures
