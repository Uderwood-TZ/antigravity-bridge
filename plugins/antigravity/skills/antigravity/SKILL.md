---
name: antigravity
description: Use Google Antigravity through the local background ACP tool when the user mentions Antigravity or 反重力 and asks to delegate a task, get a second opinion, or check its connection.
---

Use the plugin's `ask` tool for the requested handoff or `status` to test the local ACP connection. For a workspace task, pass its absolute working directory. Send the user's requested scope and the necessary context. Antigravity can access task context in that workspace under its own permission settings.

Use `plan` mode for analysis, review, and advice. Use the tool's `default` mode only when the requested task includes changes. The bridge cancels interactive permission requests and reports them back, so use the returned status when judging whether any changes were completed. Follow the user's requirement to run in the background through ACP. If Antigravity requests sign-in, report the CLI sign-in requirement and keep account credentials out of chat.

Report Antigravity's output separately from any independent checks. Use the tool's stop reason and response text to distinguish a completed response from a timeout or blocked action.
