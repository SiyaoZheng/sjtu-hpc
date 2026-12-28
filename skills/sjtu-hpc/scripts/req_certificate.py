#!/usr/bin/env python3
"""Request or renew an SJTU HPC SSH certificate, preserving existing keys.

Derived from SJTU-HPC/SJTU-SLURM-Skill, commit
facbe03c0f6f5daae495031170c5efb97b5d45d1.
Retains POST /gen_key and POST /sign_cert; adds existing-public-key renewal.
"""

import argparse
from pathlib import Path
import subprocess
import sys
from hpc_auth import (APIError, add_credentials_arguments, api_request,
                      credentials_dir, load_token, write_private)


def generate_key_pair(token, hpc_user):
    return api_request("/gen_key", token=token, accept="application/json",
                       payload={"domain": "pi", "hpc_user": hpc_user}, timeout=600)


def sign_cert(token, hpc_user, public_key, valid_time=3600):
    # Check locally before sending anything: a misselected private key, config,
    # or token file must never be submitted as a public key.
    parts = public_key.split()
    if ("\n" in public_key or len(parts) < 2
            or not parts[0].startswith(("ssh-", "ecdsa-", "sk-"))
            or "-cert-" in parts[0]):
        raise ValueError("Expected one OpenSSH public key.")
    key = " ".join(parts[:2])
    result = subprocess.run(["ssh-keygen", "-lf", "-"], input=key + "\n",
                            text=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    if result.returncode:
        raise ValueError("Invalid OpenSSH public key.")
    certificate = api_request("/sign_cert", token=token, timeout=600, payload={
        "domain": "pi", "hpc_user": hpc_user, "principals": [hpc_user],
        "public_key": key, "valid_time": valid_time,
    }).strip()
    if not certificate:
        raise ValueError("The API returned an empty certificate; existing files were kept.")
    return certificate + "\n"


def certificate_path(public_path):
    name = public_path.name
    stem = name[:-4] if name.endswith(".pub") else name
    return public_path.with_name(stem + "-cert.pub")


def main():
    parser = argparse.ArgumentParser(description="Request or renew an SJTU HPC SSH certificate")
    parser.add_argument("hpc_user", help="Actual HPC username for the certificate")
    add_credentials_arguments(parser)
    parser.add_argument("--public-key", type=Path,
                        help="Sign this existing public key; its private key is kept in place")
    parser.add_argument("--certificate-file", type=Path,
                        help="Certificate output path (default: alongside the public key)")
    parser.add_argument("--valid-time", type=int, default=3600,
                        help="Requested certificate validity in seconds (default: 3600)")
    args = parser.parse_args()
    if args.valid_time <= 0:
        parser.error("--valid-time must be positive.")
    directory = credentials_dir(args)
    public_path = (args.public_key or directory / "id_ed25519.pub").expanduser().absolute()
    private_path = public_path.with_name(public_path.name.removesuffix(".pub"))
    output = (args.certificate_file or certificate_path(public_path)).expanduser().absolute()
    protected = {public_path.resolve(), private_path.resolve(), (directory / "hpc_token").resolve()}
    if output.resolve() in protected:
        parser.error("Certificate output must differ from the key and token files.")
    try:
        token = load_token(directory)
        if args.public_key is None:
            if private_path.exists() != public_path.exists():
                raise ValueError("Only one key file exists. Select the matching --public-key or another credential directory.")
            if not private_path.exists():
                pair = generate_key_pair(token, args.hpc_user)
                if not isinstance(pair, dict):
                    raise ValueError("The API returned an invalid key-pair response.")
                private_key = pair.get("private_key")
                public_key = pair.get("public_key")
                if not isinstance(private_key, str) or not private_key.strip() or not isinstance(public_key, str) or not public_key.strip():
                    raise ValueError("The API returned an incomplete key pair.")
                write_private(private_path, private_key, overwrite=False)
                write_private(public_path, public_key, overwrite=False)
        public_key = public_path.read_text(encoding="utf-8").strip()
        if not public_key:
            raise ValueError("The selected public key is empty.")
        certificate = sign_cert(token, args.hpc_user, public_key, args.valid_time)
        write_private(output, certificate)
        print(f"Certificate saved to {output}; public key: {public_path}")
        return 0
    except (APIError, OSError, ValueError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
