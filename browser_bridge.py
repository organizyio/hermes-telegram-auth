"""One-use browser handoff over an owner-only Unix socket and SSH."""

import os
import socket
import time
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def handoff(home, active):
    directory = Path(home) / "subauth-browser"
    directory.mkdir(mode=0o700, exist_ok=True)
    info = directory.lstat()
    if directory.is_symlink() or info.st_uid != os.getuid() or info.st_mode & 0o077:
        raise PermissionError("Private browser directory required")
    address = directory / "pending.sock"
    with socket.socket(socket.AF_UNIX) as listener:
        listener.bind(str(address))
        peer = None
        try:
            listener.listen(1)
            listener.settimeout(0.25)

            def launch(url):
                nonlocal peer
                deadline = time.monotonic() + 900
                while active() and time.monotonic() < deadline:
                    try:
                        peer, _ = listener.accept()
                    except TimeoutError:
                        continue
                    peer.settimeout(3)
                    if active():
                        peer.sendall(url.encode("ascii") + b"\n")
                    return
                raise TimeoutError("Browser handoff expired")

            yield launch
        finally:
            if peer:
                peer.close()
            address.unlink(missing_ok=True)
