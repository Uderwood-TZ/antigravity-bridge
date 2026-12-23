<div align="center">

# Antigravity Bridge

### Bring Google Antigravity into your Codex workflow.

**Two agents. Independent analysis. One workspace.**

[![Release](https://img.shields.io/badge/release-v1.0.2-4285F4?style=flat-square)](CHANGELOG.md)
[![Protocol](https://img.shields.io/badge/ACP-official-5f6368?style=flat-square)](https://antigravity.google/docs/cli/acp/)
[![MCP](https://img.shields.io/badge/MCP-stdio-0ea5e9?style=flat-square)](https://modelcontextprotocol.io/)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://python.org/)
[![Windows](https://img.shields.io/badge/Windows-desktop-0078D4?style=flat-square)](#quick-start)
[![License](https://img.shields.io/badge/license-MIT-555?style=flat-square)](LICENSE)

[Quick start](#quick-start) · [Features](#what-it-can-do) · [Tools](#tools) · [Configuration](#configuration) · [Changelog](CHANGELOG.md)

</div>

---

Antigravity Bridge is an independent MCP plugin that lets Codex delegate tasks to the official local [Google Antigravity CLI](https://antigravity.google/docs/cli/acp/). It starts the CLI's ACP server as a background process and transfers the response back to Codex through MCP.

Use it as a second coding agent for implementation, independent review, testing suggestions and technical analysis. The bridge uses the CLI's existing configuration and authorization; Google provides the agent and account/model access.

## What it can do

| Capability | Details |
| --- | --- |
| **@Antigravity** | Invoke the installed Antigravity agent from a local Codex conversation. |
| **Official ACP** | Communicates through `agy acp --sandbox` using JSON-RPC. |
| **Background execution** | On Windows, the ACP subprocess starts without a visible console. |
| **Workspace-aware tasks** | Pass an absolute project directory to the agent. |
| **Plan and default modes** | Use plan for reviews or default for authorized development tasks. |
| **Permission handling** | Interactive permission requests are cancelled and reported. |
| **Bounded responses** | Stage-specific timeouts, output limits and subprocess cleanup. |

Each request starts a fresh ACP session. Independent MCP clients can run separate subprocesses, subject to account limits and workspace permissions. Avoid assigning overlapping edits to the same files.

## Quick start

### Requirements

- Windows with the ChatGPT/Codex desktop app and local plugin support.
- [The official Antigravity CLI](https://antigravity.google/docs/cli/acp/) installed and authorized.
- Python 3.10+ (the Codex runtime's bundled Python is detected when available).

```powershell
codex plugin marketplace add Uderwood-TZ/antigravity-bridge
codex plugin add antigravity@antigravity-bridge
```

Or install a local clone:

```powershell
git clone https://github.com/Uderwood-TZ/antigravity-bridge.git
cd antigravity-bridge
codex plugin marketplace add .
codex plugin add antigravity@antigravity-bridge
```

Open a fresh local Codex conversation and select **`@Antigravity`**. If the CLI needs first-time sign-in, follow [Google's official authorization flow](https://antigravity.google/docs/cli/acp/), for example `agy acp --login` in a terminal.

## Try it

> @Antigravity Independently review this repository for concurrency bugs and suggest concrete fixes.

> @Antigravity Verify this derivation and point out any assumptions that require justification.

> @Antigravity Review the proposed patch against the test suite.

## Tools

| Tool | Description |
| --- | --- |
| `status` | Verify the local CLI, ACP handshake and authenticated session creation without submitting a model prompt. |
| `ask` | Send a prompt in a specified workspace and return the agent's response, stop reason and permission feedback. |

`ask` accepts the following inputs.

| Parameter | Meaning |
| --- | --- |
| `prompt` | Required user-authorized task or question. |
| `working_directory` | Required existing absolute workspace path. |
| `mode` | `plan` by default; `default` for authorized changes. |

The prompt step has a 180-second timeout. Assistant text is collected up to 60,000 characters, with a visible truncation warning where applicable. The plugin returns its actual stop reason. A completed ACP connection or a permission refusal alone does not establish a successful model task.

## Configuration

| Variable | Purpose |
| --- | --- |
| `ANTIGRAVITY_CLI` | Optional absolute path to the official Antigravity executable. |
| `ANTIGRAVITY_BRIDGE_PYTHON` | Optional Python interpreter path. |

Executable discovery checks the override, PATH, and the standard Windows installation under local application data. The bridge uses the CLI's existing authorization; no API credentials are embedded or stored by this project.

## Permissions

The Antigravity CLI's own settings, sandbox and permissions remain active. The bridge cancels interactive ACP permission requests. Use plan mode for analysis and default mode only for user-authorized changes. Avoid assigning tasks that interfere with the user's visible desktop.

## Development

```powershell
python -m unittest discover -s tests
```

The local bridge uses Python's standard library. The official CLI and provider determine model access, quotas and availability.

## License

[MIT](LICENSE). This project is independently developed and uses Google's official ACP interface. It is not an official Google or OpenAI product.
