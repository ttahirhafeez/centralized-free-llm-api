# Security

- Never commit API keys. Keys live only in `.env` (git-ignored) or the local
  encrypted vault. CI runs a secret sweep on every change.
- This project never automates account creation or credential harvesting.
- Report vulnerabilities privately to the maintainers before public disclosure.
- If a key is ever exposed, revoke it at the provider immediately and rotate.
