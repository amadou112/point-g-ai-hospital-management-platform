Frontend unit/component tests live in [`frontend/tests`](../../frontend/tests), not here.

pnpm does not hoist `node_modules` up to this directory, so Vitest/Vite
cannot resolve package imports (`@testing-library/react`, etc.) from test
files placed outside the `frontend/` workspace. Colocating the tests inside
`frontend/` keeps them within pnpm's dependency resolution scope.

Run them with `pnpm test` from `frontend/`.
