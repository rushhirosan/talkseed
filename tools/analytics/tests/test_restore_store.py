import importlib.util
import io
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread


def _load_restore_store():
    path = Path(__file__).resolve().parents[1] / "scripts" / "restore_store.py"
    spec = importlib.util.spec_from_file_location("restore_store", path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


restore_store = _load_restore_store()


class _ArtifactHandler(BaseHTTPRequestHandler):
    zip_bytes = b""
    seen_auth_on_blob = False

    def log_message(self, format, *args):  # noqa: A003
        return

    def do_GET(self):  # noqa: N802
        if self.path == "/artifact":
            if self.headers.get("Authorization") != "Bearer test-token":
                self.send_response(401)
                self.end_headers()
                return
            self.send_response(302)
            self.send_header("Location", f"http://127.0.0.1:{self.server.server_port}/blob")
            self.end_headers()
            return
        if self.path == "/blob":
            if self.headers.get("Authorization"):
                type(self).seen_auth_on_blob = True
                self.send_response(401)
                self.end_headers()
                return
            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.end_headers()
            self.wfile.write(self.zip_bytes)
            return
        self.send_response(404)
        self.end_headers()


def _zip_bytes() -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("state.json", '{"ok": true}\n')
    return buffer.getvalue()


def test_download_zip_follows_redirect_without_forwarding_token():
    _ArtifactHandler.zip_bytes = _zip_bytes()
    _ArtifactHandler.seen_auth_on_blob = False
    server = ThreadingHTTPServer(("127.0.0.1", 0), _ArtifactHandler)
    thread = Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        url = f"http://127.0.0.1:{server.server_port}/artifact"
        payload = restore_store._download_zip(url, "test-token")
    finally:
        server.shutdown()
        thread.join(timeout=2)
        server.server_close()

    assert _ArtifactHandler.seen_auth_on_blob is False
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        assert archive.read("state.json") == b'{"ok": true}\n'
