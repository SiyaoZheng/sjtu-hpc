"""Shared support for the integrated SJTU-HPC authentication scripts.

API behavior follows SJTU-HPC/SJTU-SLURM-Skill at
facbe03c0f6f5daae495031170c5efb97b5d45d1.
"""

import json
import os
from pathlib import Path
import tempfile
import urllib.error
import urllib.request

API_BASE_URL = "https://api.hpc.sjtu.edu.cn"
TOKEN_FILENAME = "hpc_token"
DEFAULT_CREDENTIALS_DIR = Path.home() / ".ssh" / "sjtu-hpc"


class APIError(Exception):
    def __init__(self, message, http_code):
        super().__init__(message)
        self.http_code = http_code


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Credentials belong only on the configured SJTU endpoint."""

    def redirect_request(self, *args, **kwargs):
        return None


def add_credentials_arguments(parser):
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--credentials-dir", type=Path,
        help=f"Credential directory (default: {DEFAULT_CREDENTIALS_DIR})",
    )
    group.add_argument(
        "--workspace", type=Path,
        help="Use an existing upstream WORKSPACE/credentials layout",
    )


def credentials_dir(args):
    if args.credentials_dir is not None:
        path = args.credentials_dir
    elif args.workspace is not None:
        path = args.workspace / "credentials"
    else:
        path = DEFAULT_CREDENTIALS_DIR
    return path.expanduser().absolute()


def write_private(path, value, *, overwrite=True):
    """Write with owner-only permissions; replace only after a complete write."""
    path = Path(path)
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                         dir=path.parent, delete=False) as stream:
            temporary = Path(stream.name)
            os.fchmod(stream.fileno(), 0o600)
            stream.write(value)
        if overwrite:
            os.replace(temporary, path)
        else:
            os.link(temporary, path)  # Fails if the destination already exists.
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
    return path


def normalize_token(value):
    token = value.strip()
    if token.startswith("Bearer "):
        token = token[7:].strip()
    if not token:
        raise ValueError("The API returned an empty token; existing credentials were kept.")
    return token


def load_token(directory):
    path = Path(directory) / TOKEN_FILENAME
    if not path.is_file():
        raise ValueError(f"No token at {path}; the account owner can sign in locally.")
    return normalize_token(path.read_text(encoding="utf-8"))


def api_request(path, *, method="POST", payload=None, token=None,
                accept="text/plain", timeout=60):
    headers = {"Content-Type": "application/json", "Accept": accept}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(API_BASE_URL + path, data=data,
                                     headers=headers, method=method)
    try:
        with urllib.request.build_opener(NoRedirect()).open(request, timeout=timeout) as response:
            body = response.read().decode("utf-8")
    except urllib.error.HTTPError as error:
        # The server or a proxy may echo private values in the body or reason.
        error.close()
        raise APIError(f"SJTU HPC {path}: HTTP {error.code}", error.code) from None
    return json.loads(body) if accept == "application/json" else body
