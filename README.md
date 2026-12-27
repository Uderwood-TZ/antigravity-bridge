<div align="center">

<img src="assets/hero.svg" alt="Antigravity Bridge" width="100%" />

[![Release v1.0.2](https://img.shields.io/badge/release-v1.0.2-2474c6?style=flat-square)](https://github.com/Uderwood-TZ/antigravity-bridge/releases/tag/v1.0.2) [![Windows](https://img.shields.io/badge/Windows-local-1672AE?style=flat-square)](#quick-start) [![MCP](https://img.shields.io/badge/MCP-stdio-46556C?style=flat-square)](https://modelcontextprotocol.io/) [![MIT license](https://img.shields.io/badge/license-MIT-4C596A?style=flat-square)](LICENSE)

[Quick start](#quick-start) &nbsp;·&nbsp; [Tools](#tools) &nbsp;·&nbsp; [Preapproval](#optional-tool-preapproval) &nbsp;·&nbsp; [Plan and default modes](#what-it-can-do) &nbsp;·&nbsp; [Changelog](CHANGELOG.md) &nbsp;·&nbsp; [中文](#中文简介)

</div>

Ask **`@Antigravity`** for an independent review of a local checkout. Codex starts the official [Antigravity CLI](https://antigravity.google/docs/cli/acp/) in the background and returns its findings in the same conversation.

> `@Antigravity` Use plan mode to review the retry logic in this workspace. Show one sequence of events that could cause a duplicate write.

For a first check, `status` tests the CLI connection and authenticated session without sending a model prompt.

**Related projects** &nbsp;·&nbsp; [Example and setup](https://uderwood-tz.github.io/codex-bridges/projects/antigravity/) &nbsp;·&nbsp; [All 11 plugins](https://uderwood-tz.github.io/codex-bridges/#marketplace)

Test a proposed fix with [OpenCode](https://github.com/Uderwood-TZ/opencode-bridge), or ask [OpenAI Personal](https://github.com/Uderwood-TZ/openai-personal-bridge) about a specific failure case using your API quota.

## What it can do

| Capability | Details |
| --- | --- |
| **`@Antigravity`** | Invoke the installed Antigravity agent from a local Codex conversation. |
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

<details>
<summary>Install from a local clone</summary>

```powershell
git clone https://github.com/Uderwood-TZ/antigravity-bridge.git
cd antigravity-bridge
codex plugin marketplace add .
codex plugin add antigravity@antigravity-bridge
```

</details>

Open a fresh local Codex conversation and select **`@Antigravity`**. If the CLI needs first-time sign-in, follow [Google's official authorization flow](https://antigravity.google/docs/cli/acp/), for example `agy acp --login` in a terminal.

## Try it

> `@Antigravity` Independently review this repository for concurrency bugs and suggest concrete fixes.

> `@Antigravity` Verify this derivation and point out any assumptions that require justification.

> `@Antigravity` Review the proposed patch against the test suite.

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

## Optional tool preapproval

To allow Codex to call **all tools in this plugin** without a separate confirmation for each call, add the following table to `~/.codex/config.toml`. If the table already exists, update its setting in place.

```toml
[plugins."antigravity@antigravity-bridge".mcp_servers."antigravity"]
default_tools_approval_mode = "approve"
```

This covers the plugin's `status` and `ask` calls. Antigravity still runs with `agy acp --sandbox`. The bridge cancels interactive ACP permission requests and reports them to Codex.

Open a new Codex conversation and call `status` to check the installation. To restore inherited approval behavior, remove the setting. Managed approval policies can still apply. [Codex configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference)

## Permissions

Use `plan` to review code and `default` for changes you have authorized. Specify the workspace and the files the agent may edit.

## Development

```powershell
python -m unittest discover -s tests
```

The local bridge uses Python's standard library. The official CLI and provider determine model access, quotas and availability.

## License

[MIT](LICENSE). This project is independently developed and uses Google's official ACP interface. It is not an official Google or OpenAI product.

## 中文简介

用 [OpenCode](https://github.com/Uderwood-TZ/opencode-bridge) 验证修复方案，或用 [OpenAI Personal](https://github.com/Uderwood-TZ/openai-personal-bridge) 分析具体的失败场景。后者使用项目的 API 额度。 [查看示例](https://uderwood-tz.github.io/codex-bridges/projects/antigravity/#zh) · [中文插件目录](https://uderwood-tz.github.io/codex-bridges/zh/#marketplace)

在 Codex 里选 `@Antigravity`，用 `plan` 模式审查当前项目。先调用 `status` 可以检查 CLI 和登录状态。需要修改文件时，请明确指定允许改动的范围。

如需为这个插件单独开启自动批准，请按[预授权说明](#optional-tool-preapproval)修改个人配置。

---

[Back to quick start](#quick-start) &nbsp;·&nbsp; [Release notes](https://github.com/Uderwood-TZ/antigravity-bridge/releases) &nbsp;·&nbsp; [Report an issue](https://github.com/Uderwood-TZ/antigravity-bridge/issues/new)
