# Contributing

Thanks for considering a contribution to Paze Password Generator! This project is a small Python terminal application, and changes that touch password generation or vault storage need particular care.

## Before opening an issue or pull request

- Search existing issues and pull requests to avoid duplicates.
- Use synthetic passwords and temporary vault files in examples and tests.
- Never include real credentials, master passwords, encrypted vault files or personal data in an issue, commit, test fixture or screenshot.
- For a suspected vulnerability, follow [SECURITY.md](SECURITY.md) instead of publishing exploit details in a public issue.

## Development setup

Python 3.12 or 3.13 is used by CI.

```bash
git clone https://github.com/ParsaEynali/PazePasswordGenerator.git
cd PazePasswordGenerator
python -m venv .venv
```

Activate the environment:

- Linux/macOS: `source .venv/bin/activate`
- Windows PowerShell: `.venv\Scripts\Activate.ps1`

Install dependencies and run the checks:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m compileall -q main.py tests
python -m unittest discover -s tests -v
```

## What to test

Add or update regression tests for behavior changed by your contribution. Prefer deterministic assertions and temporary directories. Do not rely on timing or random-collision thresholds for security claims.

For vault changes, consider tests for:

- Correct-password round trips and wrong-password rejection.
- Ciphertext tampering and malformed envelope/schema input.
- Unicode names and passwords, duplicate names and invalid control characters.
- Failed writes preserving the previous vault and rolling back in-memory state.
- Detached read results that cannot mutate persisted state.
- File permissions on platforms that support POSIX permission semantics.
- Legacy-file migration and failure-safe behavior.

For generator changes, test supported boundaries, invalid types, character-pool guarantees and predictable/common password patterns. Strength labels must remain documented as estimates rather than guarantees.

## Pull request guidelines

- Keep changes focused and explain the user-visible and security impact.
- Include a concise summary, rationale, test commands and results.
- Update README or security documentation when behavior, limitations or setup instructions change.
- Do not claim a feature is secure merely because unit tests pass.
- Avoid adding dependencies unless they provide a clear benefit; explain licensing and maintenance implications.
- Keep code compatible with supported Python versions.
- Ensure GitHub Actions is green before requesting a merge.
- Never commit generated vaults, temporary files, local environments or secrets.

## Style

Follow the existing straightforward Python style. Prefer small functions, explicit validation and readable tests over clever abstractions. Avoid broad exception handling unless the failure boundary is intentional and documented.

## License

By submitting a contribution, you agree that it is provided under the repository's MIT License.
