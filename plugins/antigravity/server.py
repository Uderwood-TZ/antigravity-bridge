"""Local MCP tools backed by the official Antigravity ACP subprocess."""

import json
import os
from pathlib import Path
from queue import Empty, Queue
import shutil
import subprocess
import sys
from threading import Thread
import time


class AcpError(RuntimeError):
    pass


VERSION = "1.0.2"


def write_json(stream, message):
    stream.write(json.dumps(message, ensure_ascii=True) + "\n")
    stream.flush()


def agy_path():
    configured = os.environ.get("ANTIGRAVITY_CLI")
    if configured:
        candidate = Path(configured).expanduser()
        if not candidate.is_file():
            raise AcpError("ANTIGRAVITY_CLI does not point to an installed executable.")
        return candidate.resolve()
    found = shutil.which("agy.exe") or shutil.which("agy")
    if found:
        return Path(found)
    profile = Path.home()
    local_app_data = Path(os.environ.get("LOCALAPPDATA", profile / "AppData" / "Local"))
    for parent in (local_app_data, profile / "AppData" / "Local"):
        candidate = parent / "agy" / "bin" / "agy.exe"
        if candidate.is_file():
            return candidate
    raise AcpError("The official Antigravity CLI was not found. Install agy, add it to PATH, or set ANTIGRAVITY_CLI.")


class AcpSession:
    def __init__(self, directory):
        self.process = subprocess.Popen(
            [str(agy_path()), "acp", "--sandbox"],
            cwd=directory,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            encoding="utf-8",
            errors="replace",
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        self.messages = Queue()
        self.reader = Thread(target=self.read_messages, daemon=True)
        self.reader.start()
        self.next_id = 0
        self.chunks = []
        self.reply_length = 0
        self.skipped_approval = False

    def read_messages(self):
        try:
            for line in self.process.stdout:
                try:
                    message = json.loads(line)
                except ValueError:
                    continue
                if isinstance(message, dict):
                    self.messages.put(message)
        finally:
            self.messages.put(None)

    def close(self):
        try:
            self.process.stdin.close()
        except OSError:
            pass
        try:
            self.process.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
                self.process.wait(timeout=5)
        self.reader.join(timeout=1)
        self.process.stdout.close()

    def request(self, method, parameters, timeout=15):
        self.next_id += 1
        request_id = self.next_id
        write_json(self.process.stdin, {
            "jsonrpc": "2.0",
            "id": request_id,
            "method": method,
            "params": parameters,
        })
        deadline = time.monotonic() + timeout
        while True:
            try:
                message = self.messages.get(timeout=max(0, deadline - time.monotonic()))
            except Empty:
                raise AcpError(f"Antigravity timed out during {method}.") from None
            if message is None:
                raise AcpError(f"Antigravity closed the connection during {method}.")
            if "method" in message:
                self.handle_agent_message(message)
                continue
            if message.get("id") != request_id:
                continue
            if "error" not in message:
                return message.get("result") or {}
            error = message["error"]
            if error.get("code") == -32000 or "authentication required" in error.get("message", "").lower():
                raise AcpError("Antigravity CLI sign-in is required. Sign in once using agy acp --login.")
            raise AcpError(f"Antigravity returned ACP error {error.get('code')} during {method}.")

    def handle_agent_message(self, message):
        method = message["method"]
        if "id" in message:
            response = {"jsonrpc": "2.0", "id": message["id"]}
            if method == "session/request_permission":
                self.skipped_approval = True
                response["result"] = {"outcome": {"outcome": "cancelled"}}
            else:
                response["error"] = {"code": -32601, "message": "Client operation unavailable"}
            write_json(self.process.stdin, response)
            return
        if method != "session/update":
            return
        update = message.get("params", {}).get("update", {})
        content = update.get("content", {})
        if update.get("sessionUpdate") == "agent_message_chunk" and content.get("type") == "text":
            chunk = content.get("text", "")[:max(0, 60000 - self.reply_length)]
            if chunk:
                self.chunks.append(chunk)
                self.reply_length += len(chunk)


TOOLS = [
    {
        "name": "status",
        "description": "Check the local Antigravity CLI, ACP connection, and session authentication without submitting a model prompt.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"readOnlyHint": True},
    },
    {
        "name": "ask",
        "description": "Send a task to the official local Antigravity ACP agent in the background and return its response.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "prompt": {"type": "string", "minLength": 1},
                "working_directory": {"type": "string", "description": "Absolute path to the user's task workspace."},
                "mode": {"type": "string", "enum": ["plan", "default"], "default": "plan"},
            },
            "required": ["prompt", "working_directory"],
            "additionalProperties": False,
        },
    },
]


def call_tool(name, arguments):
    if name not in ("status", "ask"):
        raise AcpError(f"Unknown tool: {name}")
    if name == "status":
        directory = Path(__file__).resolve().parent
    else:
        directory = Path(arguments["working_directory"])
        if not directory.is_absolute() or not directory.is_dir():
            raise AcpError("working_directory must be an existing absolute directory.")
        prompt = arguments["prompt"]
        if not isinstance(prompt, str) or not prompt.strip():
            raise AcpError("Provide a nonempty prompt.")
        mode = arguments.get("mode", "plan")
        if mode not in ("plan", "default"):
            raise AcpError("mode must be plan or default.")
        directory = directory.resolve()
    agent = AcpSession(directory)
    try:
        initialized = agent.request("initialize", {
            "protocolVersion": 1,
            "clientInfo": {"name": "codex-antigravity", "version": VERSION},
            "clientCapabilities": {},
        })
        if initialized.get("protocolVersion") != 1:
            raise AcpError("Antigravity did not negotiate ACP version 1.")
        session = agent.request("session/new", {"cwd": str(directory), "mcpServers": []}, timeout=30)
        agent_version = initialized.get("agentInfo", {}).get("version", "unknown")
        if name == "status":
            return f"Antigravity {agent_version}: ACP connection and session creation verified. No prompt submitted."
        session_id = session["sessionId"]
        modes = session.get("modes") or {}
        if modes.get("currentModeId") != mode:
            agent.request("session/set_mode", {"sessionId": session_id, "modeId": mode})
        result = agent.request("session/prompt", {
            "sessionId": session_id,
            "prompt": [{"type": "text", "text": prompt}],
        }, timeout=180)
        report = [f"Antigravity stop reason: {result.get('stopReason', 'unknown')}"]
        if agent.skipped_approval:
            report.append("Antigravity requested interactive permission. That action was cancelled.")
        if agent.reply_length == 60000:
            report.append("Response may be truncated at 60,000 characters.")
        report.append("".join(agent.chunks) or "Antigravity returned no text.")
        return "\n\n".join(report)
    finally:
        agent.close()


def respond(message):
    if not isinstance(message, dict):
        return None
    request_id = message.get("id")
    method = message.get("method")
    if "id" not in message:
        return None
    response = {"jsonrpc": "2.0", "id": request_id}
    params = message.get("params", {})
    if method == "initialize":
        response["result"] = {
            "protocolVersion": params.get("protocolVersion", "2025-11-25"),
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "antigravity", "version": VERSION},
        }
    elif method == "ping":
        response["result"] = {}
    elif method == "tools/list":
        response["result"] = {"tools": TOOLS}
    elif method == "tools/call":
        try:
            text = call_tool(params["name"], params.get("arguments", {}))
            failed = False
        except (AcpError, OSError, KeyError, ValueError, subprocess.SubprocessError) as error:
            text = str(error)
            failed = True
        response["result"] = {"content": [{"type": "text", "text": text}], "isError": failed}
    else:
        response["error"] = {"code": -32601, "message": "Method unavailable"}
    return response


if __name__ == "__main__":
    for incoming in sys.stdin:
        try:
            request = json.loads(incoming)
        except (ValueError, RecursionError):
            continue
        reply = respond(request)
        if reply is not None:
            write_json(sys.stdout, reply)
