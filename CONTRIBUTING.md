# Contributing

## Conventional Commits

Use Conventional Commits:

- `feat:` new features
- `fix:` bug fixes
- `chore:` maintenance
- `docs:` documentation
- `refactor:` refactoring
- `test:` tests

Example:

```
feat: add subscription selector
```

## Local Checks

- `make lint`
- `make test`


## Verification and releases

Run `cd apps/api && poetry run pytest -q` from the repository root after installing the documented dependencies. Include a regression test for changed behavior. For this project, review resource attribution, forecast windows, web type checking and Helm validation. Use synthetic inputs and omit credentials and customer records from issues.

For a milestone, wait for relevant checks on the exact commit. Compare it with the last tag, document the user-visible change, include reproduction steps and list known limitations. Choose the next unused semantic version according to compatibility. Keep deployment separate from tagging. If a rollout fails, restore the previous working deployment and document the fix in a new patch.
