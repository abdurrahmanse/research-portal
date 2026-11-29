## What this changes

Module ID (M01 to M20) and issue:

## How it was checked

- [ ] `pnpm format:check && pnpm lint && pnpm check-types && pnpm test && pnpm build`
- [ ] Tried in the browser

## Review

- [ ] The API enforces permissions and permission denial is tested
- [ ] New migrations upgrade and downgrade
- [ ] Important actions are audited
- [ ] No secrets or real student data
- [ ] Module document, `docs/FEATURES.md` and alignment tables updated
- [ ] Differences from the blueprints recorded in `docs/adr/`
- [ ] English only
