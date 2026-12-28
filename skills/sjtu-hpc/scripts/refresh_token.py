#!/usr/bin/env python3
"""Refresh a token using the official SJTU-HPC PATCH /token endpoint.

Derived from SJTU-HPC/SJTU-SLURM-Skill, commit
facbe03c0f6f5daae495031170c5efb97b5d45d1.
"""

import argparse
import sys
from hpc_auth import (APIError, TOKEN_FILENAME, add_credentials_arguments,
                      api_request, credentials_dir, load_token,
                      normalize_token, write_private)


def refresh_token(current_token):
    return normalize_token(api_request("/token", method="PATCH", payload={},
                                       token=current_token))


def main():
    parser = argparse.ArgumentParser(description="Refresh an existing SJTU HPC API token")
    add_credentials_arguments(parser)
    args = parser.parse_args()
    directory = credentials_dir(args)
    try:
        new_token = refresh_token(load_token(directory))
        path = write_private(directory / TOKEN_FILENAME, new_token)
        print(f"Refreshed token saved to {path}")
        return 0
    except (APIError, OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
