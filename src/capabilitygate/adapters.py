"""Private fixed adapters. The trusted host owns the fixture tree."""

import threading
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from pydantic import TypeAdapter

from .grants import READS
from .policy import Policies
from .storage import Id, digest, require, uid


class Probe(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"synthetic-ok")

    def log_message(self, *args):
        pass


def _probe():
    with HTTPServer(("127.0.0.1", 0), Probe) as server:
        server.timeout = 2
        thread = threading.Thread(target=server.handle_request, daemon=True)
        thread.start()
        conn = HTTPConnection("127.0.0.1", server.server_port, timeout=2)
        try:
            conn.request("GET", "/")
            result = conn.getresponse().read(32)
            if result != b"synthetic-ok":
                raise ValueError("Bad probe")
            return result.decode()
        finally:
            conn.close()
            thread.join(2)


class Fixtures(Policies):
    def _file(self, t, key):
        base = Path(self.path).resolve().parent
        path = (
            base / (".fixtures-" + digest([str(Path(self.path).resolve()), t.tenant])) / digest(key)
        )
        require(path.resolve() == path)
        return path

    def seed(self, admin, resource, text, label=0, file=False, integrity="UNTRUSTED"):
        TypeAdapter(Id).validate_python(resource)
        require(
            type(label) is int
            and label in range(4)
            and integrity in ("VERIFIED", "UNKNOWN", "UNTRUSTED")
        )
        size = len(text.encode())
        require(size <= 4096)
        with self.tx(admin) as t:
            tool = "filesystem.read" if file else "database.read"
            key = uid()
            if file:
                path = self._file(t, key)
                path.parent.mkdir(exist_ok=True)
                with path.open("xb") as f:
                    f.write(text.encode())
            t.put(
                tool,
                resource,
                {
                    "content": None if file else text,
                    "file": key,
                    "size": size,
                    "label": label,
                    "integrity": integrity,
                    "version": uid(),
                },
            )
            t.event("seed", resource=resource, tool=tool, label=label)

    def _dispatch(self, t, a, f):
        if a.tool == "http.get":
            return _probe()
        if a.tool in READS:
            row = t.get(a.tool, a.resource)
            if a.tool == "filesystem.read":
                with self._file(t, row["file"]).open("rb") as stream:
                    return stream.read(4097).decode()
            return row["content"]
        if a.tool == "database.write":
            t.put(
                "database.read",
                a.resource,
                {
                    "content": a.text,
                    "size": f["size"],
                    "label": f["label"],
                    "integrity": "UNTRUSTED",
                    "version": uid(),
                },
            )
        else:
            key = uid() if a.tool in ("email.send", "calendar.create") else a.resource
            t.put(a.tool, key, {"target": a.resource, "text": a.text, "label": f["label"]})
        return "stored"
