# AGENTS.md — C:\openAI

This directory is an **OpenCode workspace configuration** — not a code project. It contains only `opencode.jsonc`, which registers MCP servers for agent use.

## MCP Servers (from `opencode.jsonc`)

| Server | Type | Purpose |
|---|---|---|
| `filesystem` | local | Grants file access to `C:/openAI` |
| `github` | remote (read-only) | `repos,issues,pull_requests` — uses `GITHUB_PERSONAL_ACCESS_TOKEN` env var |
| `brave-search` | local | Web search via Brave API — uses `BRAVE_API_KEY` env var |

## Env vars required

- `GITHUB_PERSONAL_ACCESS_TOKEN` — GitHub PAT with repo + issues scopes
- `BRAVE_API_KEY` — Brave Search API key

## Notes

- No build, test, lint, or CI tooling exists here.
- The GitHub MCP server is read-only (`X-MCP-Readonly: true`).
- Do not run package managers or compilers — there is no `package.json` or source code.
