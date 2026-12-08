# Security Policy

## Scope

This repository is a study-notes corpus plus small Python/JavaScript tooling (corpus validators, TSV exporters, duplicate finders) and GitHub Actions CI. There is no server, no user data store, and no executable shipped to end users.

**In scope:**

- The Python tooling under `tools/` (validators, exporters, fixers)
- The CI workflows under `.github/workflows/`
- The npm scripts and release process

**Out of scope:**

- The linguistic content itself — wrong German forms, glosses, or plurals are **content bugs**, not security issues; report them with the *Content correction* issue template.
- Third-party GitHub Actions and npm dependencies — report those upstream; this repo pins tooling via `package.json`.

## Reporting a vulnerability

Please **do not** open a public issue for security vulnerabilities. Instead:

- Use GitHub's [private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories) for this repository (Security tab → *Report a vulnerability*), or
- Contact the maintainer directly via GitHub (**@alisadeghiaghili**).

Include where possible:

1. A description of the vulnerability and its impact
2. Steps to reproduce (a failing command, a crafted file, or a workflow run)
3. The affected files, tool, and version/tag
4. Any suggested fix

## Response

- We aim to acknowledge reports within **7 days**.
- Confirmed issues are fixed on `main` and noted in the [CHANGELOG](CHANGELOG.md) under the next patch release.
- Reporters will be credited in the release notes unless they prefer anonymity.

## Supported versions

| Version | Supported           |
|---------|---------------------|
| 0.7.x   | :white_check_mark:  |
| < 0.7   | :x:                 |

Older tags remain available for study but do not receive security fixes.