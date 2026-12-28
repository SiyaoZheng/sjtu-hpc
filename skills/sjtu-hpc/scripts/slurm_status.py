#!/usr/bin/env python3
"""Read π and 思源 in parallel. A partition can be visible at both logins."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import re
import subprocess
import sys
import time


HOSTS = {"pi": "pilogin.hpc.sjtu.edu.cn", "sy": "sylogin.hpc.sjtu.edu.cn"}
GROUPS = {
    "pi": {"cpu", "huge", "192c6t", "dgx2", "debug"},
    "sy": {"64c512g", "a100", "a800", "debug64c512g", "debuga100", "win32"},
    "arm": {"arm128c256g", "debugarm", "scnet_arm"},
}
QUERIES = {
    "queues": (
        "partition availability time_limit nodes_A_I_O_T cpus_A_I_O_T",
        "sinfo -h -o '%P|%a|%l|%F|%C'",
    ),
    "gpu": (
        "partition node state gres gres_used cpus_A_I_O_T",
        "sinfo -Nh -p dgx2,a100,a800 -O "
        "'Partition:24|,NodeList:48|,StateLong:24|,Gres:100|,GresUsed:200|,CPUsState:48'",
    ),
    "jobs": (
        "job_id partition state elapsed time_limit start reason_or_nodes name",
        """squeue -h -u "$USER" -o '%i|%P|%T|%M|%l|%S|%R|%j'""",
    ),
    "job": (
        "job_id partition state exit_code submit start end elapsed",
        """sacct -nPX -u "$USER" -o JobID,Partition,State,ExitCode,Submit,Start,End,Elapsed -j """,
    ),
}


def query(alias, command, columns):
    def run(args):
        return subprocess.run(["ssh", *args], stdin=subprocess.DEVNULL,
                              capture_output=True, text=True, errors="replace",
                              timeout=25, check=True).stdout

    try:
        config = run(["-G", alias])
        if f"hostname {HOSTS[alias]}" not in config.splitlines():
            return {"error": f"Check ssh -G {alias}: unexpected destination"}
        prefix = """scontrol show config | awk '$1=="ClusterName" {print "SLURM_SCOPE=" $3}'; """
        output = run(["-nT", "-o", "BatchMode=yes", "-o", "ConnectTimeout=10",
                      "-o", "StrictHostKeyChecking=yes", alias, prefix + command])
        _, marker, content = output.partition("SLURM_SCOPE=")
        cluster, _, rest = content.partition("\n")
        if not marker or not cluster.strip():
            return {"error": "Cannot identify Slurm scheduler"}
        rows = []
        for line in rest.splitlines():
            if not line.strip():
                continue
            fields = line.split("|", len(columns) - 1)
            if len(fields) != len(columns):
                return {"error": "Unexpected Slurm output format"}
            row = dict(zip(columns, (value.strip() for value in fields)))
            row["partition"] = row["partition"].removesuffix("*")
            rows.append(row)
        return {"cluster": cluster.strip(), "rows": rows, "at": time.monotonic_ns()}
    except subprocess.TimeoutExpired:
        return {"error": "SSH/Slurm query timed out"}
    except subprocess.CalledProcessError as exc:
        return {"error": f"SSH/Slurm exit {exc.returncode}; check login and command"}
    except OSError:
        return {"error": "OpenSSH unavailable"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", choices=QUERIES)
    parser.add_argument("job_id", nargs="?", help="numeric ID or array ID_task, for job only")
    args = parser.parse_args()
    columns, command = QUERIES[args.query]
    if args.query == "job":
        if not re.fullmatch(r"[0-9]+(?:_[0-9]+)?", args.job_id or ""):
            parser.error("job requires a numeric job ID or array ID_task")
        command += args.job_id
    elif args.job_id is not None:
        parser.error("only job takes an ID")

    with ThreadPoolExecutor(max_workers=2) as pool:
        pending = {h: pool.submit(query, h, command, columns.split()) for h in HOSTS}
        replies = {h: result.result() for h, result in pending.items()}

    # Login visibility may overlap or differ. Keep every distinct resource once.
    records = {}
    entries = {}
    for h, reply in replies.items():
        if "error" in reply:
            entries[h] = reply
            continue
        cluster = reply["cluster"]
        entries[h] = {"cluster": cluster, "row_count": len(reply["rows"])}
        for row in reply["rows"]:
            key = (cluster, row.get("job_id", row["partition"]), row.get("node", ""))
            if key not in records or reply["at"] > records[key][0]:
                records[key] = (reply["at"], row)
    groups = {"pi": [], "sy": []}
    for key, (_, row) in sorted(records.items()):
        group = next((g for g, parts in GROUPS.items() if row["partition"] in parts), "other")
        groups.setdefault(group, []).append({"cluster": key[0], **row})
    complete = all("error" not in e for e in entries.values())
    print(json.dumps({"query": args.query, "at": datetime.now(timezone.utc).isoformat(),
                      "complete": complete, "entries": entries, "groups": groups},
                     ensure_ascii=False))
    return 0 if complete else 1


if __name__ == "__main__":
    sys.exit(main())
