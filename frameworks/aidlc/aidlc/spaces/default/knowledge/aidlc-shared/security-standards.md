# Gatehouse Security Standards (cross-cutting)

> Team knowledge (Tier 2), loaded by **every** AI-DLC agent on every stage. This is
> reference material that agents weigh while they work. The non-negotiables live as
> rules in `memory/org.md`, and the deterministic checks live in
> `.ai-governance/` and CI.

## Data classification

| Class | Examples | Allowed in code / fixtures / artifacts? |
|---|---|---|
| Public | Product names, public API docs | Yes |
| Internal | Service names, architecture notes | Yes |
| Confidential | Account numbers, transfer amounts tied to a person | Synthetic values only (e.g. `acct_a`, `acct_b`) |
| Restricted | Credentials, keys, PAN, national IDs | Never |

## Secure coding for payment flows

- **Idempotency:** every money-moving write accepts an idempotency key. Replays return the original result, and reusing a key with a different payload is rejected.
- **Money:** use integer minor units (cents) and validate that amounts are positive integers at the boundary.
- **Validation:** reject at the boundary and fail closed. Raise explicit error types and never return silent defaults.
- **Logging:** log IDs and outcomes, never full payloads, account numbers or secrets.
- **Dependencies:** a new dependency needs a security review before it appears in a design or plan.

## Control references

The CI evidence bundle maps each PR to these controls. The mapping is illustrative,
so confirm it with your auditor.

| Control objective | SOC 2 (TSC 2017) | ISO/IEC 27001:2022 Annex A |
|---|---|---|
| Change management | CC8.1 | A.8.32 Change management |
| Access to source code / scope limits | CC6.1 | A.8.4 Access to source code |
| Segregation of duties | CC8.1 | A.5.3 Segregation of duties |
| Security testing in development | CC8.1 | A.8.29 Security testing in development and acceptance |
| Secure development lifecycle | CC8.1 | A.8.25 Secure development life cycle |
