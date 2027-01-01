# Vault

Local encrypted key store. See `vault.py` for the design. Keys are encrypted at rest with a passphrase only you know, never leave your machine, and are loaded into the router environment at start. Never commit a vault file.
