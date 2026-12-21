#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Snapshot both Expeed clusters of a running z6ii machine with fossil_dumper.py.

Each cluster runs its own SMP T-Kernel in its own physical address space, so one dump each:
PREFIX-mas.elf (vCPUs 0-1) and PREFIX-sla.elf (vCPUs 2-3, when the slave runs). The machine is
paused once for both, so the two come from the same instant, and resumed afterwards if it ran.
For each dump the machine's dump-cluster property (qemu/z6ii.c) puts that cluster's address space
in QEMU's system memory, which is what dump-guest-memory reads.

Usage: dump_clusters.py --qmp SOCKET --fossil fossil_dumper.py -o PREFIX
"""
import argparse
import json
import os
import socket
import subprocess
import sys

# the vCPUs of each cluster: the master's are made first (z6ii_init, then z6ii_build_slave)
CLUSTERS = (("mas", 0), ("sla", 2))


class Qmp:
    """One QMP connection. The socket takes one client at a time: close it before fossil_dumper runs."""

    def __init__(self, sock_path):
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.connect(sock_path)
        self.f = self.sock.makefile("rwb")
        self.f.readline()  # the greeting
        self.execute("qmp_capabilities")

    def execute(self, cmd, **args):
        msg = {"execute": cmd, **({"arguments": args} if args else {})}
        self.f.write((json.dumps(msg) + "\n").encode())
        self.f.flush()
        while True:
            r = json.loads(self.f.readline())
            if "return" in r or "error" in r:
                return r

    def close(self):
        self.f.close()
        self.sock.close()


def qmp_once(sock_path, cmd, **args):
    q = Qmp(sock_path)
    try:
        return q.execute(cmd, **args)
    finally:
        q.close()


def set_cluster(sock_path, name):
    return qmp_once(sock_path, "qom-set", path="/machine", property="dump-cluster", value=name)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--qmp", required=True, help="the machine's QMP unix socket (run_emulator.sh's OUT/qmp.sock)")
    ap.add_argument("--fossil", required=True, help="fossil_dumper.py")
    ap.add_argument("-o", "--output", required=True, help="output prefix: PREFIX-mas.elf, PREFIX-sla.elf")
    a = ap.parse_args()
    prefix = os.path.abspath(a.output)  # QEMU writes the file: give it an absolute path

    was_running = qmp_once(a.qmp, "query-status")["return"]["running"]
    if was_running:
        qmp_once(a.qmp, "stop")
    written, failed = [], False
    try:
        for name, cpu in CLUSTERS:
            r = set_cluster(a.qmp, name)
            if "error" in r:
                if name == "sla":
                    print("no slave cluster in this run (SLAVE=0): master only")
                    break
                sys.exit(f"dump-cluster {name}: {r['error'].get('desc')}")
            out = f"{prefix}-{name}.elf"
            print(f"== {name} cluster (vCPUs {cpu}-{cpu + 1}) -> {out}", flush=True)
            # the VM is paused, so fossil_dumper leaves it paused
            rc = subprocess.call(
                [sys.executable, a.fossil, "--qmp", f"unix:{a.qmp}", "-o", out, "--cpu", str(cpu),
                 "--extra", f"Z6II:Cluster:{name}"]
            )
            if rc != 0:
                print(f"fossil_dumper failed for the {name} cluster (exit {rc})", file=sys.stderr)
                failed = True
                break
            written.append(out)
    finally:
        # resume even if restoring the system memory view fails
        try:
            set_cluster(a.qmp, "none")
        finally:
            if was_running:
                qmp_once(a.qmp, "cont")
                print("VM running again.")
    for out in written:
        print(f"wrote {out}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
