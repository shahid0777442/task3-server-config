#!/usr/bin/env python3
"""Check ten things from BASELINE.md section 1 on api-01, api-02 and web-01.

Usage: python3 check_baseline.py [snapshots_folder]
Exit code: 0 if everything is OK, 2 if anything is DIFFERENT.
"""
import json
import sys
from pathlib import Path

HOSTS = {"api-01": "api", "api-02": "api", "web-01": "web"}

PACKAGES = {
    "openssh-server": "1:8.9p1-3ubuntu0.11",
    "openssl": "3.0.2-0ubuntu1.19",
    "chrony": "4.2-2ubuntu2",
    "unattended-upgrades": "2.8ubuntu1",
    "prometheus-node-exporter": "1.3.1-1ubuntu0.22.04.2",
    "rsyslog": "8.2112.0-2ubuntu2.2",
    "curl": "7.81.0-1ubuntu1.20",
}
FORBIDDEN = ["telnetd", "rsh-server"]
SERVICES = ["ssh", "cron", "rsyslog", "chrony", "unattended-upgrades",
            "prometheus-node-exporter"]
SYSCTL = {
    "net.ipv4.tcp_syncookies": "1",
    "kernel.randomize_va_space": "2",
    "fs.file-max": "2097152",
    "net.ipv4.conf.all.accept_redirects": "0",
}
# name: (uid, groups, shell)
USERS = {
    "ubuntu": (1000, {"adm", "sudo", "ubuntu"}, "/bin/bash"),
    "deploy": (1001, {"deploy"}, "/bin/bash"),
    "nodeexp": (998, {"nodeexp"}, "/usr/sbin/nologin"),
    "debasish": (1101, {"adm", "sudo"}, "/bin/bash"),
    "lipsa": (1102, {"adm"}, "/bin/bash"),
    "farhan": (1103, {"adm", "sudo"}, "/bin/bash"),
}
ROLE_USERS = {"api": {"kathavan": (1100, {"kathavan"}, "/usr/sbin/nologin")}}


def lines(path):
    """Non-empty lines that are not comments."""
    text = path.read_text(encoding="utf-8")
    return [l.strip() for l in text.splitlines()
            if l.strip() and not l.strip().startswith("#")]


def sshd_settings(path):
    """sshd uses the FIRST value it reads, so never overwrite a keyword."""
    settings = {}
    for line in lines(path):
        parts = line.split(None, 1)
        if parts[0].lower() == "match":  # conditional blocks start here
            break
        if len(parts) == 2:
            settings.setdefault(parts[0].lower(), parts[1].strip())
    return settings


def check(folder, role):
    """Return [(check name, [problems])] for one server. No problems = OK."""
    facts = json.loads((folder / "facts.json").read_text(encoding="utf-8"))
    packages = dict(l.split(None, 1) for l in lines(folder / "packages.txt"))
    services = dict(l.split(None, 1) for l in lines(folder / "services.txt"))
    ssh = sshd_settings(folder / "sshd_config")
    sysctl = {}
    for line in lines(folder / "sysctl.conf"):
        key, value = line.split("=", 1)
        sysctl[key.strip()] = " ".join(value.split())
    users = {}
    for line in lines(folder / "users.txt"):
        name, uid, groups, shell = line.split(":")
        users[name] = (int(uid), set(groups.split(",")), shell)

    results = []

    def add(name, problems):
        results.append((name, problems))

    zone = facts.get("timezone")
    add("Time zone is Etc/UTC",
        [] if zone == "Etc/UTC" else [f"is {zone}"])
    add("Package versions",
        [f"{p} is {packages.get(p, 'missing')}, should be {v}"
         for p, v in PACKAGES.items() if packages.get(p) != v])
    add("No forbidden packages",
        [f"{p} is installed" for p in FORBIDDEN if p in packages])
    add("Required services running",
        [f"{s} is {services.get(s, 'missing')}"
         for s in SERVICES if services.get(s) != "running"])
    for key, want in [("PermitRootLogin", "no"),
                      ("PasswordAuthentication", "no"),
                      ("MaxAuthTries", "3"),
                      ("X11Forwarding", "no")]:
        got = ssh.get(key.lower(), "not set")
        add(f"SSH {key} is {want}",
            [] if got == want else [f"is {got}"])
    add("Kernel settings",
        [f"{k} is {sysctl.get(k, 'missing')}, should be {v}"
         for k, v in SYSCTL.items() if sysctl.get(k) != v])

    allowed = {**USERS, **ROLE_USERS.get(role, {})}
    problems = [f"extra account {u}" for u in users if u not in allowed]
    problems += [f"missing account {u}" for u in allowed if u not in users]
    problems += [f"account {u} has wrong UID, groups or shell"
                 for u in allowed if u in users and users[u] != allowed[u]]
    add("Accounts", problems)
    return results


def main():
    default = Path(__file__).parent / "snapshots"
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else default
    total = 0
    for host, role in HOSTS.items():
        print(f"== {host} ({role}) ==")
        for number, (name, problems) in enumerate(check(root / host, role), 1):
            status = "DIFFERENT" if problems else "OK"
            detail = f"  <- {'; '.join(problems)}" if problems else ""
            print(f"{number:>2}. {name:<32} {status}{detail}")
            total += bool(problems)
        print()
    print(f"{total} checks are DIFFERENT")
    return 2 if total else 0


if __name__ == "__main__":
    sys.exit(main())
