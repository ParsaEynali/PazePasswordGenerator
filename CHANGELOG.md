# Changelog

Notable changes to Paze Password Generator are recorded here.

## [0.2.0] - Unreleased

### Added
- AES-256-GCM authenticated encryption for saved vault data.
- scrypt-based master-password key derivation with random salt.
- Versioned JSON vault schema and strict legacy-file parsing.
- Regression tests for password generation, secret redaction, vault integrity, validation and persistence behavior.
- Security policy, threat model and contribution guidelines.

### Changed
- Password generation uses Python's `secrets` module.
- Vault writes use a temporary file and atomic replacement; POSIX vault files are restricted to owner access.
- Strength labels conservatively penalize common and obvious predictable patterns and are documented as heuristics.
- Vault read APIs return detached records to prevent mutation outside the persistence path.
- Entry-name validation rejects Unicode control characters.

### Fixed
- Prevented vault overwrites after load failures.
- Prevented empty passwords from being saved into a vault that cannot be reopened.
- Tightened JSON version validation and strengthened tests for malformed encrypted envelopes.
- Fixed rollback behavior after failed update/delete persistence.

### Security notes
- Existing legacy vaults are encrypted on the next successful save, not merely by opening them.
- Losing the master password means losing access to the encrypted vault.
- This release has not undergone an independent security audit.
