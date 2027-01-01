![Centralized Free LLM API](banner.png)

# Centralized Free LLM API

**One API. Every free LLM. Growing daily.**

An OpenAI-compatible router over free LLM providers, with automatic failover,
quota and health tracking, a public provider registry, and a daily discovery
radar that proposes new free providers for human review.

Registry status (2027-01-01): 213 named providers — 143 with full detail, 70 name-only entries pending base-URL/limit verification on provider sites. No keys or private data.

## Bring your own keys

You create your own accounts on each provider's official site (Continue with
Google where offered), then paste your own keys into the local encrypted vault
or environment variables. Keys never leave your machine.

## What this project does NOT do

- It does **not** contain any API keys, secrets, sheets, accounts or private data.
- It does **not** automate account creation or harvest credentials. Signup is
  manual, on the provider's official page, under their terms.
- It does **not** share, pool or sell keys or accounts.
- It has **no paid route**: no card, no top-up, no trial that can bill.
  Only models verified free at zero cost may dispatch through `auto`.

Respect every provider's terms of service. Free limits change often; the
registry records what was verified and when, nothing is guaranteed.

## Quick start

```bash
cp .env.example .env   # add your own free keys
python3 -m router.server
curl localhost:3001/health
curl localhost:3001/v1/chat/completions -H 'Content-Type: application/json' \
  -d '{"model":"auto","messages":[{"role":"user","content":"Hello"}]}'
```

Set `MOCK_PROVIDERS=1` to try failover with built-in mock providers, no keys needed.

## Layout

- `router/` OpenAI-compatible server, `auto` failover, quota/health, ledger
- `registry/` public provider catalogue (names, base URLs, free limits, signup links, models)
- `radar/` daily discovery job that proposes new providers as reviewable proposals
- `vault/` local encrypted key store (keys encrypted at rest, never uploaded)
- `docs/` setup, assisted signup, safety rules
- `tests/` mock-provider failover and vault tests

Licence: Apache-2.0. Personal experimentation, bring your own keys, free tiers only.
