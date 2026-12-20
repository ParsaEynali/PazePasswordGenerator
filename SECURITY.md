# Security Policy

## Scope and status

Paze Password Generator is a small, local, terminal-based password generator and encrypted vault. It is a learning and personal-use project, **not an independently audited or certified password manager**. Do not assume it provides the same protections as a mature password-management product.

Security reports are welcome. Please do not publish working exploit details or real credentials in a public issue.

## Supported versions

Security fixes are applied to the latest release and the default branch. Older releases may not receive backports. Upgrade to the latest release before reporting an issue that may already be fixed.

## Reporting a vulnerability

Please use GitHub's private vulnerability reporting feature for this repository when it is available. If private reporting is unavailable, contact the maintainer privately through a channel listed on the GitHub profile. Include:

- A concise description and impact.
- Affected version, operating system and Python version.
- Minimal reproduction steps using synthetic data only.
- Any proposed mitigation.

Do not attach real vault files, master passwords, generated credentials or personal data. Allow reasonable time for investigation and a fix before public disclosure.

## Security design

### Password generation

- Password generation uses Python's `secrets` module, which obtains randomness from the operating system's cryptographically secure source.
- The generator ensures at least one character is selected from every enabled character pool.
- The strength label is a **local heuristic**, not an entropy measurement, crack-time prediction or security guarantee. It may misclassify passwords and should not be used as the sole basis for security decisions.

### Encrypted vault

- Vault contents are encrypted with AES-256-GCM using the `cryptography` package.
- A 256-bit encryption key is derived from the master password with scrypt (N=32768, r=8, p=1) and a fresh 16-byte random salt.
- Each save uses a fresh 12-byte random GCM nonce. A fixed application-context string is authenticated as associated data.
- The master password and derived key are not intentionally written to the vault.
- A wrong master password or modified ciphertext should fail authentication and prevent the vault from being treated as loaded.
- On POSIX systems, the temporary vault file is restricted to owner read/write permissions before atomic replacement.

### Legacy migration

Older plaintext and version-1 JSON vaults may be read by the compatibility parser. They are encrypted only after the next successful save. Back up the original vault before upgrading or migrating. Do not delete the backup until the encrypted vault has been reopened successfully.

## Important limitations and user responsibilities

- **Master-password loss is unrecoverable.** There is no password reset or recovery mechanism.
- A weak or reused master password reduces protection against offline guessing. Use a unique, long master password.
- Malware, keyloggers, compromised operating systems, malicious terminal sessions, memory inspection and an attacker with access to an unlocked process are outside the protection offered by vault encryption.
- The explicit “Display for copy” action prints stored passwords in plaintext to the terminal. Terminal scrollback, screen recording, shell/session logging or screenshots may retain that output.
- The application currently has no secure clipboard lifecycle, automatic vault lock, multi-process file locking or remote synchronization.
- Atomic replacement reduces the risk of partial writes, but it does not guarantee protection against hardware failure, filesystem bugs or every power-loss scenario.
- Python strings and process memory are not securely zeroized by this application.
- Dependency and platform security depend on the Python runtime, operating system and installed packages.

## Safe handling

- Never commit `pass.txt`, vault backups, master passwords, real credentials or test fixtures containing secrets.
- Keep backups encrypted and access-controlled.
- Install dependencies from the project's `requirements.txt` in a trusted environment.
- Review changes to cryptography, serialization, file permissions and error handling carefully.
