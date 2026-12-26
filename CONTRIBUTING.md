# Contributing

## Making changes

1. Create a branch for your change.
2. Keep workflow inputs and behavior compatible with existing callers, or document
   any breaking change and its migration.
3. Update the [README](README.md) and [changelog](CHANGELOG.md) when applicable.
4. Run the local checks below and describe the results in your pull request.

## Local checks

Use Python 3.11:

```bash
python3 -m unittest discover -s tests -v
python3 -m compileall -q .github/scripts tests
```

GitHub Actions runs the helper tests on pushes and pull requests. Changes to
reusable workflows should also be tested in a caller before relying on them.

## Security and licensing

Never commit credentials, secrets, or private data. Contributions are licensed
under the [Apache License 2.0](LICENSE).
