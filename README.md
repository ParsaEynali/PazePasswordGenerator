<div align="center">

<img src="preview/preview.svg" alt="Paze Password Generator — terminal UI with ASCII banner and colored menus" width="100%" />

# 🔐 Paze Password Generator

**A bilingual (English / فارسی) terminal password generator with colored menus, strength scoring and a saved-password manager.**

Built with Python's [`secrets`](https://docs.python.org/3/library/secrets.html) module — the right way to generate passwords.

[![Tests](https://github.com/ParsaEynali/PazePasswordGenerator/actions/workflows/tests.yml/badge.svg)](https://github.com/ParsaEynali/PazePasswordGenerator/actions/workflows/tests.yml)
[![License](https://img.shields.io/badge/License-MIT-3670A0?style=flat-square)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.9%2B-3670A0?style=flat-square&logo=python&logoColor=ffdd54)](https://www.python.org)
[![GitHub stars](https://img.shields.io/github/stars/ParsaEynali/PazePasswordGenerator?style=flat-square&color=eab308)](https://github.com/ParsaEynali/PazePasswordGenerator/stargazers)

</div>

---

## ✨ Features

- 🔢 **5 strength presets** (8 → 20 characters) or fully custom generation — length, lowercase, uppercase, digits, symbols
- 🎲 **Cryptographically secure** — powered by the `secrets` module, with at least one character from every selected set guaranteed
- 📊 **Strength scoring** — every password is rated Weak → Excellent and color-coded in the terminal
- 💾 **Password manager** — save, view, search, edit and delete entries
- 🌍 **Bilingual UI** — full English and Persian (فارسی) menus
- 🖥 **Retro terminal vibes** — ASCII banner, colored boxes, typewriter effects and beeps
- 📦 **Lightweight dependencies** — `colorama` for terminal styling and `cryptography` for authenticated vault encryption

## 🚀 Quick Start

```bash
git clone https://github.com/ParsaEynali/PazePasswordGenerator.git
cd PazePasswordGenerator
pip install -r requirements.txt
python main.py
```

That's it — no config, no build step. Works on Windows, macOS and Linux.

## 🎮 How to Use

1. Pick **Generate Password** and choose a level from 1 (quick, 8 chars) to 5 (paranoid, 20 chars) — or **6** for fully custom rules
2. The password is generated, scored and color-coded (🔴 Weak → 🟢 Excellent)
3. **Manage Saved Passwords** lets you search, edit, delete or display entries for copying
4. **Settings** switches the whole interface between English and فارسی

## 🔒 Security Notes

See [SECURITY.md](SECURITY.md) for the threat model, cryptographic design, known limitations and vulnerability-reporting guidance.

- Randomness comes from Python's [`secrets`](https://docs.python.org/3/library/secrets.html) module (CSPRNG) — not the predictable `random` module
- Saved passwords are stored in an authenticated encrypted vault using AES-256-GCM; the encryption key is derived from the master password with scrypt. The master password is never written to disk.
- Existing plaintext vaults are read only through a strict legacy parser and are encrypted the next time a vault change is saved. Back up legacy data before upgrading.
- Use a unique, strong master password. If it is lost, the encrypted vault cannot be recovered.
- This project has not undergone an independent security audit; do not treat it as a professionally audited password manager.

## 🤝 Contributing

Issues and PRs are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a change; it covers setup, tests, security-sensitive changes and the pull-request process.

Run the test suite:

```bash
python -m unittest discover -s tests -v
```

## 📦 Versioning

The next planned security-preview version is **v0.2.0**; it has not been published as a GitHub Release yet. See [CHANGELOG.md](CHANGELOG.md) for release notes. The project is still evolving and has not received an independent security audit.

## 📄 License

MIT — see [LICENSE](LICENSE).

👤 Created by **[@ParsaEynali](https://github.com/ParsaEynali)**

<div align="center">

**If Paze made your terminal a little more fun, drop a star** ⭐

</div>
