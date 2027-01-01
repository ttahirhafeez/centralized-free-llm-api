# Assisted signup (manual, by design)

1. Pick a provider in `registry/providers.json` and open its official `signup_url`.
2. Sign up yourself, using Continue with Google where the provider offers it.
   This project never automates signup, never sees your password, and never
   harvests credentials. Manual OAuth on the provider's own page is the only route.
3. Create an API key in the provider console, named e.g. `centralized-api`.
4. Paste the key into your local vault or `.env` under the provider's `env_key`.
5. Restart the router; `GET /v1/providers` shows it configured, `model:"auto"`
   starts using it with failover.

Free only: if a provider asks for a card, payment or top-up, stop and mark it
in the registry instead of paying.
