import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS / "lib"))
sys.path.insert(0, str(SCRIPTS / "checks" / "network"))

import calls
import engine
import measure
import server

CLIENT = (
    "import requests\n\n\n"
    "def load(ids):\n"
    "    for item in ids:\n"
    "        requests.get(f\"https://api.example.com/items/{item}\")\n\n\n"
    "def poll(url):\n"
    "    while True:\n"
    "        requests.get(url, timeout=5)\n")
SAFE = (
    "SESSION = make_session()\n\n\n"
    "async function load(ids) {\n"
    "  const res = await fetch('/api/items?ids=' + ids.join(','), { signal: AbortSignal.timeout(10000) })\n"
    "  return res.json()\n"
    "}\n")
NGINX = (
    "server {\n"
    "    listen 443 ssl;\n"
    "    location /assets/ {\n"
    "        root /srv;\n"
    "    }\n"
    "}\n")
NGINX_OK = (
    "server {\n"
    "    listen 443 ssl http2;\n"
    "    gzip on;\n"
    "    location /assets/ {\n"
    "        add_header Cache-Control \"public, max-age=31536000, immutable\";\n"
    "    }\n"
    "}\n")
APP = "import { createServer } from 'node:http'\nconst server = createServer(handle)\n"


def found(module, text, rel):
    with tempfile.TemporaryDirectory() as base:
        path = Path(base) / rel
        path.parent.mkdir(parents=True)
        path.write_text(text, encoding="utf-8")
        files = [measure.describe(path, Path(base))]
        return sorted((item["rule"], item["line"]) for item in module.check(files, Path(base), {})[0])


class CallsTest(unittest.TestCase):
    def test_flags_timeout_loop_reuse_and_endless_retry(self):
        self.assertEqual(found(calls, CLIENT, "app/client.py"), [(1, 6), (2, 6), (4, 6), (4, 11), (8, 10)])

    def test_bounded_shared_call_gives_nothing(self):
        self.assertEqual(found(calls, SAFE, "src/api.js"), [])

    def test_tests_are_skipped(self):
        self.assertEqual(found(calls, CLIENT, "tests/test_client.py"), [])


class ServerTest(unittest.TestCase):
    def test_nginx_flags_compression_http2_and_cache(self):
        self.assertEqual(found(server, NGINX, "deploy/site.conf"), [(5, 1), (6, 3), (9, 2)])

    def test_tuned_nginx_gives_nothing(self):
        self.assertEqual(found(server, NGINX_OK, "deploy/site.conf"), [])

    def test_app_server_without_compression_or_proxy(self):
        self.assertEqual(found(server, APP, "server/main.ts"), [(5, 2)])

    def test_every_rule_has_a_phase(self):
        self.assertEqual(set(engine.PHASES), set(engine.RULES))


if __name__ == "__main__":
    unittest.main()
