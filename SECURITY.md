# Security Policy

## Supported Versions

This is a learning project. Only the latest version on `main` is maintained.

| Version | Supported |
| ------- | --------- |
| latest (main) | ✅ |
| older commits | ❌ |

## Reporting a Vulnerability

If you find a security issue in this project, please **do not open a public GitHub issue**.

Instead, email the maintainer directly or open a [private GitHub security advisory](https://github.com/smritikc/securenotes/security/advisories/new).

Please include:
- A description of the vulnerability
- Steps to reproduce it
- What the impact could be

I'll try to respond within 48 hours. If it's a real issue I'll credit you in the fix commit.

## Known Intentional Weaknesses

This project was built as a security learning exercise. Some older commits intentionally contain vulnerabilities (SQL injection, missing CSRF, plaintext passwords) which are then progressively fixed. Do not use any non-main branch in production.
