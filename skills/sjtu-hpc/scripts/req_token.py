#!/usr/bin/env python3
"""Request a token using the official SJTU-HPC POST /token endpoint.

Derived from SJTU-HPC/SJTU-SLURM-Skill, commit
facbe03c0f6f5daae495031170c5efb97b5d45d1.
Local integration uses a hidden prompt or stdin instead of a password argument.
"""

import argparse
import getpass
import sys
from hpc_auth import (APIError, TOKEN_FILENAME, add_credentials_arguments,
                      api_request, credentials_dir, normalize_token, write_private)


def request_token(operator, password):
    return normalize_token(api_request("/token", payload={
        "domain": "pi", "operator": operator, "password": password,
    }))


def main():
    parser = argparse.ArgumentParser(description="Request an SJTU HPC API token")
    parser.add_argument("username", help="Actual HPC account username")
    parser.add_argument("--password-stdin", action="store_true",
                        help="Read the password from stdin, supplied by a password manager")
    add_credentials_arguments(parser)
    args = parser.parse_args()
    if args.password_stdin:
        password = sys.stdin.read().rstrip("\r\n")
    elif sys.stdin.isatty():
        password = getpass.getpass("HPC password: ")
    else:
        parser.error("Use an interactive terminal or supply the password with --password-stdin.")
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
