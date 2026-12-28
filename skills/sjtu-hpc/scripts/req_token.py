#!/usr/bin/env python3
"""Request a token using the official SJTU-HPC POST /token endpoint.

Derived from SJTU-HPC/SJTU-SLURM-Skill, commit
facbe03c0f6f5daae495031170c5efb97b5d45d1.
For the account owner to run directly in a private, interactive terminal.
"""

import argparse
import getpass
import sys
import warnings
from hpc_auth import (APIError, TOKEN_FILENAME, add_credentials_arguments,
                      api_request, credentials_dir, normalize_token, write_private)


def request_token(operator, password):
    return normalize_token(api_request("/token", payload={
        "domain": "pi", "operator": operator, "password": password,
    }))


def main():
    parser = argparse.ArgumentParser(description="Request an SJTU HPC API token")
    parser.add_argument("username", help="Actual HPC account username")
    add_credentials_arguments(parser)
    args = parser.parse_args()
    if not sys.stdin.isatty():
        parser.error("Run this command directly in your own interactive terminal.")
    try:
        with warnings.catch_warnings():
            # Never fall back to getpass's echoed input mode.
            warnings.simplefilter("error", getpass.GetPassWarning)
            password = getpass.getpass("HPC password: ")
    except (getpass.GetPassWarning, EOFError, OSError):
        parser.error("Hidden terminal input unavailable; sign in via the account portal.")
    if not password:
        parser.error("Password is empty.")
    try:
        token = request_token(args.username, password)
        path = write_private(credentials_dir(args) / TOKEN_FILENAME, token)
        print(f"Token saved to {path}")
        return 0
    except (APIError, OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
