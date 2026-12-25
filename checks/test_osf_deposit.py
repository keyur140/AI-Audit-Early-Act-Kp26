# AI AUDIT ACT KP26: an LLM-based automated audit of AI systems against the EU AI Act, compared with UK principles-based expectations
# Author: KEYUR SHAILESHKUMAR PATEL
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: (1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; (2) Independent researcher
# Conducted independently; not an official Brunel University London project.
# SPDX-License-Identifier: AGPL-3.0-only
"""Tests of tools/osf_deposit.py against a small stand-in for OSF on this computer. Nothing leaves the machine.

    python -m unittest discover -s checks        # standard library only
"""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import osf_deposit as osf  # noqa: E402

SECRET = "not-a-real-token"


class StandIn(BaseHTTPRequestHandler):
    """The few OSF addresses that the tool uses, with the answers that OSF gives."""

    def log_message(self, *a):
        pass

    def send(self, body, code=200):
        self.send_response(code)
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())

    def handle_any(self):
        o, m = self.server.osf, self.command
        url = urlparse(self.path)
        path, q = url.path, parse_qs(url.query)
        data = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        o["log"].append((m, path))
        if self.headers.get("Authorization") != f"Bearer {SECRET}":
            return self.send({"errors": "who are you"}, 401)
        if o["broken"].get(m, 0) > 0:
            o["broken"][m] -= 1
            return self.send({"errors": "try later"}, 502)
        if path.startswith("/files/"):
            name = unquote(q["name"][0]) if "name" in q else next(n for n, f in o["files"].items() if path.endswith(f["path"]))
            o["files"][name] = {"path": f"/id{len(name)}{ord(name[0])}", "sha256": hashlib.sha256(data + o["spoil"]).hexdigest()}
            return self.send({"data": {}}, 201)
        node = {"id": "dr1", "attributes": o["draft"], "relationships": {"branched_from": {"data": {"id": "node1"}}}}
        body = json.loads(data) if data else {}
        if path == "/draft_registrations/" and m == "POST":
            o["drafts"] = [{"id": "dr1", "attributes": o["draft"]}]
            return self.send({"data": node}, 201)
        if path == "/draft_registrations/dr1/":
            if m == "PATCH":
                o["draft"].update(body["data"]["attributes"])
            return self.send({"data": node})
        if path.endswith("/relationships/subjects/"):
            o["subjects"] = body["data"]
            return self.send(body)
        if path == "/draft_registrations/dr1/subjects/":
            return self.send({"data": o["subjects"]})
        if path == "/draft_nodes/node1/files/osfstorage/":            # two pages, to test that the second is read
            items = [{"attributes": {"name": n, "path": f["path"], "extra": {"hashes": {"sha256": f["sha256"]}}}}
                     for n, f in sorted(o["files"].items())]
            second = "page" in q
            following = f"{osf.API}{path}?page=2" if len(items) > 2 and not second else None
            return self.send({"data": items[2:] if second else items[:2], "links": {"next": following}})
        if path == "/registrations/" and m == "POST":
            o["registrations"].append({"id": "reg01", "attributes": {"title": o["draft"]["title"]}})
            return self.send({"data": o["registrations"][-1]}, 201)
        if path == "/subjects/":
            wanted = q["filter[text]"][0]
            return self.send({"data": [{"id": "s-" + wanted[:3], "attributes": {"text": wanted}, "relationships": {
                "parent": {"data": {"id": "top"}}}}] if wanted.startswith("Art") else []})
        fixed = {
            "/subjects/top/": {"id": "top", "attributes": {"text": "Engineering"}, "relationships": {"parent": {"data": None}}},
            "/licenses/": [{"id": "lic", "attributes": {"name": "Other"}}],
            f"/schemas/registrations/{osf.SCHEMA}/schema_blocks/": [{"id": "b", "attributes": {
                "block_type": "select-input-option", "display_text": osf.KNOWN_ANSWER + ". Really."}}],
            "/users/me/registrations/": o["registrations"], "/users/me/draft_registrations/": o["drafts"],
            "/registrations/reg01/identifiers/": [{"attributes": {"category": "doi", "value": "10.17605/OSF.IO/REG01"}}]}
        return self.send({"data": fixed[path]}) if path in fixed else self.send({"errors": path}, 404)

    do_GET = do_POST = do_PUT = do_PATCH = handle_any


class Deposit(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(("127.0.0.1", 0), StandIn)
        self.osf = self.server.osf = {"log": [], "files": {}, "draft": {}, "drafts": [], "registrations": [], "subjects": [],
                                      "broken": {}, "spoil": b""}
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        here = f"http://127.0.0.1:{self.server.server_port}"
        self.saved = osf.API, osf.FILES, osf.WAIT, os.environ.get("OSF_TOKEN")
        osf.API, osf.FILES, osf.WAIT = here, here + "/files", 0
        os.environ["OSF_TOKEN"] = SECRET
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)
        for name in ("a.pdf", "b c.txt", "d.zip"):
            (self.folder / name).write_text(name)
        (self.folder / osf.LIST).write_text("".join(f"{osf.sha256(p)}  {p.name}\n" for p in sorted(self.folder.iterdir())))
        self.out = io.StringIO()
        self.quiet = contextlib.redirect_stdout(self.out)
        self.quiet.__enter__()

    def tearDown(self):
        self.quiet.__exit__(None, None, None)
        osf.API, osf.FILES, osf.WAIT, token = self.saved
        os.environ.pop("OSF_TOKEN")
        if token is not None:
            os.environ["OSF_TOKEN"] = token
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def stops(self, words, *call):
        with self.assertRaises(SystemExit) as e:
            call[0](*call[1:])
        self.assertIn(words, str(e.exception))

    def test_draft_then_submit(self):
        did = osf.draft(self.folder, None)
        self.assertEqual(set(self.osf["files"]), {"a.pdf", "b c.txt", "d.zip", osf.LIST})
        self.assertEqual(self.osf["draft"]["registration_responses"][osf.SUMMARY], osf.text()["Summary"])
        self.assertEqual([s["id"] for s in self.osf["subjects"]], ["s-Art", "top"])
        self.assertEqual(self.osf["registrations"], [])                       # a draft publishes nothing
        self.stops("ask the author first", osf.submit, self.folder, did, False)
        self.assertEqual(self.osf["registrations"], [])
        self.assertEqual(osf.submit(self.folder, did, True), "reg01")
        self.assertEqual(osf.doi("reg01"), "10.17605/OSF.IO/REG01")
        self.stops("already registered", osf.submit, self.folder, did, True)  # never twice
        self.stops("already registered", osf.draft, self.folder, None)
        self.assertEqual(len(self.osf["registrations"]), 1)
        self.assertNotIn(SECRET, self.out.getvalue())

    def test_resume_sends_only_what_is_missing(self):
        osf.draft(self.folder, None)
        del self.osf["files"]["d.zip"]
        self.osf["files"]["a.pdf"]["sha256"] = "0" * 64
        self.stops("--resume dr1", osf.draft, self.folder, None)
        self.osf["log"].clear()
        osf.draft(self.folder, "dr1")
        self.assertEqual(sum(p.startswith("/files/") for _, p in self.osf["log"]), 2)

    def test_wrong_bytes_or_words_stop_it(self):
        self.osf["spoil"] = b"!"
        self.stops("other bytes", osf.draft, self.folder, None)
        self.osf["spoil"] = b""
        osf.draft(self.folder, "dr1")
        self.osf["files"]["extra.txt"] = {"path": "/x", "sha256": "1"}
        self.stops("not in the folder", osf.submit, self.folder, "dr1", True)
        del self.osf["files"]["extra.txt"]
        self.osf["draft"]["registration_responses"][osf.SUMMARY] += "."
        self.stops("summary is different", osf.submit, self.folder, "dr1", True)
        (self.folder / "a.pdf").write_text("changed later")
        self.stops("build it again", osf.check, self.folder, "dr1")
        self.assertEqual(self.osf["registrations"], [])

    def test_reading_is_tried_again_but_registering_is_not(self):
        self.osf["broken"] = {"GET": 2, "PUT": 1}
        did = osf.draft(self.folder, None)
        self.osf["broken"] = {"POST": 1}
        self.stops("502", osf.submit, self.folder, did, True)
        self.assertEqual(self.osf["log"].count(("POST", "/registrations/")), 1)


if __name__ == "__main__":
    unittest.main()
