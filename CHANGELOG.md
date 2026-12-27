# Changelog

### Documentation · 2026-12-28

- Added an English and Chinese guide with a worked example and setup requirements. Linked OpenCode and OpenAI Personal for related workflows. Existing commands, defaults and plugin versions are unchanged.

### Documentation · 2026-12-25

- Added a project banner, direct links to setup and tools, and a worked Codex prompt. The Chinese overview covers the default workflow.
- Separated review and implementation examples and documented the distinction between Codex tool approval and Antigravity's own ACP permission requests.
- Added an opt-in TOML example for the MCP server bundled with this GitHub marketplace. Users can enable it per plugin and restore inherited behavior by removing the setting.

## 1.0.2

First public marketplace release.

- Packaged the existing custom MCP-to-ACP Antigravity bridge for installation through a standalone GitHub-backed Codex marketplace.
- Replaced machine-specific MCP launcher paths with a portable Windows launcher, including bundled-Python discovery and an optional Python override.
- Added Antigravity executable discovery through PATH and an explicit override, preserving compatibility with the normal Windows installation.
- Hardened subprocess shutdown if the ACP input pipe has already closed or ordinary termination exceeds its deadline.
- Made the MCP JSON-RPC entry point ignore malformed, non-object messages instead of failing on them.
- Preserved the existing status and ask tools, plan/default modes, permission behavior, answer limit and background execution.
- Verified five regression tests, two simultaneous standalone MCP clients, and two simultaneous fresh Codex app-server clients using the official Antigravity CLI 1.6.3. All four real prompts returned their own expected response with an `end_turn` stop reason.

## 1.0.1

Verified historical local plugin baseline. The installed bridge provided a status check and background ask through the official ACP CLI, workspace selection, plan/default modes, a 180-second prompt timeout, and cancellation of interactive permission requests. This was the local implementation used before the public packaging release.

An exact earlier 1.0.0 source or changelog is unavailable in the current local installation, so its individual changes are not reconstructed here.
