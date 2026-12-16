"""First registration and scoped inference for an isolated Hermes home."""

import base64
import hashlib
import secrets
import time
import uuid
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlsplit

import httpx
import jwt

ISSUER = "https://auth.openai.com"
API = "https://api.openai.com/v1"
NAME = "subauth-chatgpt-plan"
BOOT = "dynamic_agent_client"
SCOPE = "openid profile email offline_access resource.invoke chatgpt.tokens.use.direct"


class Failure(Exception):
    pass


def check(ok, stage):
    if not ok:
        raise Failure(stage)


def ok(response, stage):
    check(response.status_code == 200, f"{stage} HTTP {response.status_code}")
    return response.json()


def challenge(verifier):
    return (
        base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest())
        .decode()
        .rstrip("=")
    )


class Listener(HTTPServer):
    result = None

    def get_request(self):
        conn, peer = super().get_request()
        conn.settimeout(2)
        return conn, peer

    def handle_error(self, *args):
        pass  # Never emit request details.


class Callback(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        server = self.server
        valid = False
        try:
            uri = urlsplit(self.path)
            query = parse_qs(uri.query, keep_blank_values=True, max_num_fields=16)
            valid = (
                self.headers.get_all("Host") == [server.host]
                and not uri.scheme
                and not uri.netloc
                and not uri.fragment
                and uri.path == "/auth/callback"
                and all(len(values) == 1 for values in query.values())
                and secrets.compare_digest(query.get("state", [""])[0], server.state)
            )
            if valid:
                server.result = {k: v[0] for k, v in query.items()}
        except (TypeError, ValueError):
            pass
        self.send_response(200 if valid else 400)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(
            b"Return to Hermes for the result." if valid else b"Invalid callback."
        )


class Plan:
    def __init__(self, client, host_id, issuer=ISSUER, api=API):
        self.http, self.host_id, self.issuer, self.api = client, host_id, issuer, api

    def keys(self):
        for delay in (0, 2, 5, 10):
            time.sleep(delay)
            response = self.http.get(self.issuer + "/.well-known/jwks.json")
            if response.status_code < 500:
                break
        return jwt.PyJWKSet.from_dict(ok(response, "Signing keys"))

    def authorize(self, launch, active, timeout=300, port=0):
        keys = self.keys()  # Avoid authorizing when verification is unavailable.
        verifier, nonce = secrets.token_urlsafe(64), secrets.token_urlsafe(32)
        deadline = time.monotonic() + timeout

        def pending():
            check(time.monotonic() < deadline and active(), "Expired or cancelled")

        with Listener(("127.0.0.1", port), Callback) as server:
            server.state = secrets.token_urlsafe(32)
            server.host = f"127.0.0.1:{server.server_port}"
            redirect = f"http://{server.host}/auth/callback"
            query = urlencode(
                {
                    "client_id": BOOT,
                    "response_type": "code",
                    "agent_name_hint": "Hermes Telegram Auth",
                    "ext_agent_host_id": self.host_id,
                    "scope": SCOPE,
                    "resource": self.api,
                    "redirect_uri": redirect,
                    "state": server.state,
                    "nonce": nonce,
                    "code_challenge_method": "S256",
                    "code_challenge": challenge(verifier),
                }
            )
            pending()
            launch(self.issuer + "/api/accounts/authorize?" + query)
            server.timeout = 0.25
            while server.result is None:
                pending()
                server.handle_request()
            callback = server.result
        pending()
        issued = callback.get("client_id", "")
        check(
            "error" not in callback
            and callback.get("code")
            and issued.strip()
            and issued != BOOT
            and callback.get("iss", self.issuer) == self.issuer,
            "Registration denied or incomplete",
        )
        tokens = ok(
            self.http.post(
                self.issuer + "/api/accounts/oauth/token",
                data={
                    "grant_type": "authorization_code",
                    "code": callback["code"],
                    "client_id": issued,
                    "redirect_uri": redirect,
                    "resource": self.api,
                    "code_verifier": verifier,
                },
            ),
            "Exchange",
        )
        try:
            return self.validate(tokens, issued, nonce, keys, pending)
        except BaseException:
            self.discard(issued, tokens.get("refresh_token"))
            raise

    def validate(self, tokens, issued, nonce, keys, pending):
        pending()
        raw = tokens["id_token"]
        kid = jwt.get_unverified_header(raw)["kid"]
        key = keys[kid]
        check(
            key.algorithm_name == "RS256" and key.public_key_use in (None, "sig"),
            "Signing key",
        )
        claims = jwt.decode(
            raw,
            key.key,
            algorithms=["RS256"],
            issuer=self.issuer,
            audience=issued,
            options={"require": ["sub", "nonce", "exp", "iat", "aud"]},
        )
        check(
            claims["aud"] in (issued, [issued]) and claims.get("azp", issued) == issued,
            "Unexpected audience or authorized party",
        )
        check(
            claims["sub"] and secrets.compare_digest(claims["nonce"], nonce), "Identity"
        )
        check(
            tokens["token_type"].lower() == "bearer"
            and tokens["access_token"]
            and tokens["refresh_token"]
            and int(tokens["expires_in"]) > 0
            and {"chatgpt.tokens.use.direct", "resource.invoke"}
            <= set(tokens["scope"].split()),
            "Plan access missing",
        )
        pending()
        return {
            "access_token": tokens["access_token"],
            "refresh_token": tokens["refresh_token"],
            "expires_at_ms": int(time.time() + int(tokens["expires_in"])) * 1000,
            "extra": {
                "issuer": self.issuer,
                "client_id": issued,
                "sub": claims["sub"],
                "id_token": raw,
                "scope": tokens["scope"],
                "ext_agent_host_id": self.host_id,
            },
        }

    def model(self, entry):
        headers = {"Authorization": "Bearer " + entry.access_token}
        models = ok(self.http.get(self.api + "/models", headers=headers), "Models")[
            "models"
        ]
        model = next((m["slug"] for m in models if m.get("visibility") == "list"), None)
        check(model, "No visible model")
        return model

    def infer(self, entry):
        from agent.auxiliary_client import resolve_provider_client

        model = self.model(entry)
        client, resolved = resolve_provider_client(
            "custom",
            model=model,
            explicit_base_url=self.api,
            explicit_api_key=entry.access_token,
            raw_codex=True,
            api_mode="codex_responses",
        )
        check(
            client
            and resolved == model
            and str(client.base_url).rstrip("/") == self.api
            and client.api_key == entry.access_token,
            "Unexpected Hermes route",
        )
        self.check_response(client, model)

    @staticmethod
    def check_response(client, model):
        # Hermes can return partial text on EOF. Require a terminal event too.
        from types import SimpleNamespace

        from agent.auxiliary_client import CodexAuxiliaryClient

        completed = False

        def create(**kwargs):
            nonlocal completed
            check(
                kwargs.get("store") is False and kwargs.get("stream") is True,
                "Unexpected inference mode",
            )
            with client.with_options(max_retries=0, timeout=30).responses.create(
                **kwargs
            ) as stream:
                for event in stream:
                    if event.type == "response.completed":
                        completed = event.response.status == "completed"
                    check(
                        event.type
                        not in {"error", "response.failed", "response.incomplete"},
                        "Inference failed",
                    )
                    yield event

        guarded = SimpleNamespace(
            api_key=client.api_key,
            base_url=client.base_url,
            responses=SimpleNamespace(create=create),
        )
        response = CodexAuxiliaryClient(guarded, model).chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": "Reply with OK."}],
            timeout=30,
        )
        check(completed, "Incomplete stream")
        check(response.choices[0].message.content, "Empty response")

    def revoke(self, entry):
        return self.revoke_pair(entry.extra["client_id"], entry.refresh_token)

    def discard(self, client_id, token):
        if token and self.revoke_pair(client_id, token):
            print("Rejected session revoked.")
        else:
            print(
                "Revocation unconfirmed. Disconnect the test app in ChatGPT settings."
            )

    def revoke_pair(self, client_id, token):
        for delay in (0, 1, 2):
            time.sleep(delay)
            try:
                r = self.http.post(
                    self.issuer + "/api/accounts/oauth/revoke",
                    data={
                        "client_id": client_id,
                        "token": token,
                        "token_type_hint": "refresh_token",
                    },
                )
                if r.status_code < 500:
                    return r.status_code == 200
            except httpx.HTTPError:
                continue
        return False


def add_grant(pool, grant):
    from agent.credential_pool import AUTH_TYPE_OAUTH, PooledCredential

    pool.add_entry(
        PooledCredential(
            provider=NAME,
            id=uuid.uuid4().hex,
            label="ChatGPT plan",
            auth_type=AUTH_TYPE_OAUTH,
            source="manual:plan",
            priority=0,
            **grant,
        )
    )
    return True


def register(plan, launch, active, timeout=300):
    from agent.credential_pool import load_pool
    from providers import register_provider
    from providers.base import ProviderProfile

    def handler(action, args):
        if action != "add":
            return False
        check(active() and not load_pool(NAME).entries(), "Fresh profile required")
        grant = plan.authorize(launch, active, timeout)
        try:
            pool = load_pool(NAME)
            check(active() and not pool.entries(), "Profile changed")
            add_grant(pool, grant)
        except BaseException:
            plan.discard(grant["extra"]["client_id"], grant["refresh_token"])
            raise
        return True

    register_provider(
        ProviderProfile(
            name=NAME,
            display_name="Hermes Telegram Auth",
            base_url=plan.api,
            auth_type="oauth_external",
            api_mode="codex_responses",
            env_vars=(),
            auth_handler=handler,
        )
    )
