import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


PLUGIN = Path(__file__).resolve().parents[1] / "plugins" / "antigravity"
spec = importlib.util.spec_from_file_location("antigravity_bridge", PLUGIN / "server.py")
bridge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)


class BridgeTests(unittest.TestCase):
    def test_manifest_and_mcp_version_match(self):
        manifest = json.loads((PLUGIN / ".codex-plugin" / "plugin.json").read_text())
        result = bridge.respond({"id": 1, "method": "initialize"})["result"]
        self.assertEqual(result["serverInfo"]["version"], manifest["version"])

    def test_tool_discovery(self):
        result = bridge.respond({"id": 1, "method": "tools/list"})["result"]
        self.assertEqual({tool["name"] for tool in result["tools"]}, {"status", "ask"})

    def test_non_object_messages_and_notifications_are_ignored(self):
        self.assertIsNone(bridge.respond([]))
        self.assertIsNone(bridge.respond({"method": "notifications/initialized"}))

    def test_cli_override(self):
        with tempfile.TemporaryDirectory() as directory:
            executable = Path(directory, "agy.exe")
            executable.touch()
            with patch.dict(os.environ, {"ANTIGRAVITY_CLI": str(executable)}):
                self.assertEqual(bridge.agy_path(), executable.resolve())
            with patch.dict(os.environ, {"ANTIGRAVITY_CLI": str(executable) + ".missing"}):
                with self.assertRaises(bridge.AcpError):
                    bridge.agy_path()

    def test_invalid_workspace_returns_tool_error(self):
        result = bridge.respond({"id": 1, "method": "tools/call", "params": {
            "name": "ask", "arguments": {"prompt": "check", "working_directory": "relative"},
        }})["result"]
        self.assertTrue(result["isError"])
        self.assertIn("existing absolute directory", result["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
