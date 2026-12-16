"""Offline loopback OAuth and Responses endpoints for the pinned host probe."""

import json
import time
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread
from urllib.parse import parse_qsl, urlencode, urlsplit

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

from chatgpt_auth import BOOT, NAME, SCOPE, Failure, Plan, challenge, check, register


def simulate(client, host_id, active, telegram=False):
    import providers
    from agent.credential_pool import load_pool

    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    jwk = dict(
        json.loads(jwt.algorithms.RSAAlgorithm.to_jwk(key.public_key())),
        kid="test",
        alg="RS256",
    )
    cancelled = False
    exchanges = 0
    revocations = 0

    class Server(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, data):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(
                data if isinstance(data, bytes) else json.dumps(data).encode()
            )

        def do_GET(self):
            nonlocal query
            if self.path == "/.well-known/jwks.json":
                self.reply({"keys": [jwk]})
            elif self.path == "/v1/models":
                assert self.headers["Authorization"] == "Bearer synthetic"
                self.reply(
                    {
                        "models": [
                            {"slug": "hidden", "visibility": "hide"},
                            {"slug": "test", "visibility": "list"},
                        ]
                    }
                )
            else:
                assert urlsplit(self.path).path == "/api/accounts/authorize"
                query = dict(parse_qsl(urlsplit(self.path).query))
                assert (
                    query["client_id"] == BOOT and query["ext_agent_host_id"] == host_id
                )
                assert (
                    query["code_challenge_method"] == "S256"
                    and query["resource"] == plan.api
                )
                result = {
                    "code": "once",
                    "state": query["state"],
                    "client_id": "issued",
                }
                if case == "missing":
                    del result["client_id"]
                if case == "bootstrap":
                    result["client_id"] = BOOT
                if case == "deny":
                    result = {"state": query["state"], "error": "access_denied"}
                if case == "wrong-state":
                    result["state"] = "bad"
                self.send_response(302)
                self.send_header(
                    "Location",
                    query["redirect_uri"]
                    + "?"
                    + urlencode(result)
                    + ("&code=twice" if case == "duplicate" else ""),
                )
                self.end_headers()

        def do_POST(self):
            nonlocal cancelled, exchanges, revocations
            data = self.rfile.read(int(self.headers["Content-Length"]))
            if self.path == "/v1/responses":
                assert self.headers["Authorization"] == "Bearer synthetic"
                body = json.loads(data)
                assert (
                    body["model"] == "test"
                    and body["stream"] is True
                    and body["store"] is False
                )
                self.reply(
                    b'data: {"type":"response.output_text.delta","delta":"OK","output_index":0,"content_index":0}\n\n'
                    + (
                        b"data: [DONE]\n\n"
                        if case == "truncated"
                        else b'data: {"type":"response.completed","response":{"status":"completed"}}\n\n'
                    )
                )
                return
            fields = dict(parse_qsl(data.decode()))
            if self.path == "/api/accounts/oauth/revoke":
                assert (
                    fields["client_id"] == "issued" and fields["token"] == "renewable"
                )
                revocations += 1
                self.reply(b"")
                return
            assert self.path == "/api/accounts/oauth/token"
            assert fields["client_id"] == "issued" and fields["code"] == "once"
            assert (
                fields["redirect_uri"] == query["redirect_uri"]
                and fields["resource"] == plan.api
            )
            assert challenge(fields["code_verifier"]) == query["code_challenge"]
            exchanges += 1
            now = int(time.time())
            claims = {
                "sub": "owner",
                "iss": origin,
                "aud": "issued",
                "nonce": query["nonce"],
                "iat": now,
                "exp": now + 300,
            }
            if case in ("aud", "iss", "nonce"):
                claims[case] = "other"
            if case == "success":
                claims["aud"] = ["issued"]
            if case == "multiple":
                claims["aud"] = ["issued", "other"]
            if case == "azp":
                claims["azp"] = "other"
            if case == "expired":
                claims["exp"] = now - 1
            token = jwt.encode(claims, key, algorithm="RS256", headers={"kid": "test"})
            if case == "signature":
                token = token.rsplit(".", 1)[0] + ".AAAA"
            if case == "cancel":
                cancelled = True
            self.reply(
                {
                    "access_token": "synthetic",
                    "refresh_token": "renewable",
                    "id_token": token,
                    "token_type": "Bearer",
                    "expires_in": 3600,
                    "scope": "openid" if case == "scope" else SCOPE,
                }
            )

    query = {}
    with (
        HTTPServer(("127.0.0.1", 0), Server) as server,
        ThreadPoolExecutor(1) as worker,
    ):
        origin = f"http://127.0.0.1:{server.server_port}"
        plan = Plan(client, host_id, origin, origin + "/v1")
        Thread(target=server.serve_forever, daemon=True).start()

        def launch(url):
            nonlocal future
            future = worker.submit(client.get, url, follow_redirects=True, timeout=3)

        future = None
        if telegram:
            import asyncio

            from telegram_probe import run

            case = "success"
            try:
                asyncio.run(run(plan, launch, active))
                check(exchanges == 1, "Unexpected exchange count")
                return
            finally:
                server.shutdown()
        register(plan, launch, lambda: active() and not cancelled, timeout=2)
        handler = providers.get_provider_profile(NAME).auth_handler
        try:
            for case in (
                "wrong-state",
                "duplicate",
                "deny",
                "missing",
                "bootstrap",
                "nonce",
                "aud",
                "multiple",
                "azp",
                "iss",
                "expired",
                "signature",
                "scope",
                "cancel",
                "success",
            ):
                cancelled = False
                before = exchanges
                try:
                    handler("add", None)
                except (Failure, jwt.InvalidTokenError):
                    check(case != "success", "Success rejected")
                else:
                    check(case == "success", "Invalid authorization accepted")
                invalid = case in ("wrong-state", "duplicate")
                check(
                    future.result().status_code == (400 if invalid else 200),
                    "Callback status",
                )
                check(
                    exchanges - before
                    == int(
                        not invalid and case not in ("deny", "missing", "bootstrap")
                    ),
                    "Exchange count",
                )
                check(
                    revocations == exchanges - int(case == "success"),
                    "Rejected session cleanup",
                )
                check(
                    len(load_pool(NAME).entries()) == int(case == "success"),
                    "Pool mutation",
                )
            selected = load_pool(NAME).select()
            check(
                selected.extra["sub"] == "owner"
                and selected.extra["client_id"] == "issued",
                "Identity storage",
            )
            try:
                handler("add", None)
            except Failure:
                pass
            else:
                raise Failure("Accepted repeat registration")
            case = "truncated"
            try:
                plan.infer(selected)
            except Failure as exc:
                check(str(exc) == "Incomplete stream", "Unexpected failure")
            else:
                raise Failure("Truncated stream accepted")
            case = "success"
            plan.infer(selected)
            check(
                plan.revoke(selected) and revocations == exchanges and active(),
                "Revocation or model config",
            )
            print(
                "PASS: callback, PKCE exchange, identity, cancellation, pool selection, streaming and revocation"
            )
        finally:
            server.shutdown()
