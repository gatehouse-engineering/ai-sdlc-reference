# Security Policy

## Reporting a vulnerability

Please **don't open a public issue** for security problems. Report them privately,
either through GitHub's private vulnerability reporting
(**Security → Report a vulnerability** on this repository) or by email to
**simon@gatehouse.engineering**.

Please include:
- what you found and where (file, line, or workflow step)
- how to reproduce it
- the impact you think it has (for example, a way to bypass the gate or the guard)

We aim to acknowledge reports within 3 business days.

## Scope

This is a **reference implementation**. In scope:

- Ways to get a change past `ai-sdlc-gate` that should have been blocked (guard bypasses, spec-linkage spoofing, glob-matching gaps)
- Injection issues in the workflow, the guard, or the framework scripts
- Issues in the evidence generator that could misrepresent a result

Out of scope: weaknesses in AWS AI-DLC or GitHub Spec Kit themselves (report those
upstream), and setups where the gate isn't configured as a required check.

## Supported versions

Only the latest commit on `main` is supported.
