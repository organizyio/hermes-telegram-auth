import runpy
import socket
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode

from browser_bridge import handoff

validate = runpy.run_path(
    str(Path(__file__).resolve().parents[1] / "scripts/open-gateway-login.py")
)["validate"]


class BrowserBridgeTests(unittest.TestCase):
    def test_private_single_use_socket(self):
        with tempfile.TemporaryDirectory(dir="/tmp") as home:
            path = Path(home) / "subauth-browser/pending.sock"
            with (
                handoff(home, lambda: True) as launch,
                ThreadPoolExecutor(1) as pool,
                socket.socket(socket.AF_UNIX) as client,
            ):
                client.connect(str(path))
                future = pool.submit(launch, "synthetic")
                self.assertEqual(client.recv(100), b"synthetic\n")
                future.result()
            self.assertFalse(path.exists())
            with (
                handoff(home, lambda: False) as launch,
                self.assertRaises(TimeoutError),
            ):
                launch("synthetic")

    def test_browser_checks_origin_and_redirect(self):
        url = "https://auth.openai.com/api/accounts/authorize?" + urlencode(
            {
                "client_id": "dynamic_agent_client",
                "code_challenge_method": "S256",
                "redirect_uri": "http://127.0.0.1:25000/auth/callback",
            }
        )
        validate(url, 25000)
        for bad in [
            url.replace("25000", "25001"),
            url.replace("auth.openai.com", "example.invalid"),
            url + "&redirect_uri=bad",
        ]:
            with self.assertRaises(SystemExit):
                validate(bad, 25000)
