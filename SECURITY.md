# Security

This is a one-person, local-first tool. The threat surface is small on purpose. This document spells out exactly what the tool does and does not do with data — useful both for users and for anyone reviewing the code.

## What the tool reads

- Files inside the vault directory you pass to the CLI (typically `~/Vault` or wherever you ran `thoughtshift init`).
- Specifically: `daily-reads/*.md`, `preferences.md`, `log.md`, `.thoughtshift/recommender.md`.
- The tool does not read anything outside the vault directory.

## What the tool writes

- New daily files in `daily-reads/` when you save the LLM's output (you do this manually).
- The `url_verified:` line in each daily file's frontmatter, written by `thoughtshift verify`.
- Nothing else. No global config, no cache, no log file outside the vault.

## What the tool sends over the network

Exactly one kind of request: `thoughtshift verify` makes HEAD (and on 403/405/501, GET) requests to the URLs listed in your daily-read files. The request:

- Goes directly to the URL's host. There is no proxy, no analytics server, no telemetry endpoint.
- Sends a `User-Agent` header of `thoughtshift/<version> (+https://github.com/konnichiwasan/thoughtshift)`.
- Sends no authentication, no cookies, no Referer, no custom headers.
- Has a 10-second timeout.
- Records only the HTTP status code (or the error text) back into the daily file. The response body is never read.

The tool does not contact any other server, ever. No phone-home, no usage stats, no update check.

## What the tool does NOT do

- No reading of environment variables for credentials.
- No reading of `~/.ssh`, `~/.aws`, `~/.netrc`, `~/.config/*`, or any other location associated with secrets.
- No HTTP authentication of any kind.
- No execution of LLM-produced content as code — the LLM output is treated as plain markdown text.
- No file deletion. Files in the vault are read, appended to, or have one frontmatter line replaced. Nothing is removed.

## Repository hygiene

The `.gitignore` excludes a defensive list of credential-bearing files (`.env`, `*.key`, `*.pem`, `*.token`, `.aws/`, `.ssh/`, `.netrc`, `.npmrc`, password manager exports, etc.) so they cannot be accidentally committed even if a contributor has them in the repo root on their machine.

The repository contains no API keys, tokens, or secrets. The code does not contain placeholders that look like real credentials (e.g. `sk-...` strings).

## Reporting a vulnerability

This is a personal project. Open an issue on GitHub or email the maintainer.
