# Task 3: Server Configuration as Code

Servers checked: `api-01`, `api-02`, `web-01` (synthetic snapshots from Torodo).

| File | What it is |
| --- | --- |
| `check_baseline.py` | The script (Python 3, no extra libraries) |
| `result.txt` | Its output |
| `DIFFERENCES.md` | Each difference, allowed or to be repaired, with a reason |
| `repair.yml`, `inventory.ini` | Ansible repair for two differences (not run on a real server) |
| `snapshots/` | The input files the script reads |

Run it with `python3 check_baseline.py`. Exit code 2 means something is different.

## The ten checks (BASELINE.md, section 1)

1. Time zone is `Etc/UTC`
2. The seven required packages have the listed versions
3. `telnetd` and `rsh-server` are not installed
4. The six required services are running
5. SSH `PermitRootLogin` is `no`
6. SSH `PasswordAuthentication` is `no`
7. SSH `MaxAuthTries` is `3`
8. SSH `X11Forwarding` is `no`
9. The four kernel (sysctl) settings have the listed values
10. Only the listed accounts (plus the role's service account) exist, with the right UID, groups and shell

## The repair

1. Remove `sanjib` from api-01 and api-02.
2. Set `MaxAuthTries 3` and `X11Forwarding no` on api-01.

To undo repair 2, restore the backup of `sshd_config` that Ansible makes and reload ssh. After repair 1, also check the `deploy` and `ubuntu` accounts for any SSH key that belongs to Sanjib.

## Explanation

The most dangerous difference is that the account `sanjib` still exists on api-01 and api-02, although his last working day was 31 October. It belongs to the `sudo` group, so anyone who can still log in with it may get full control of a production API server. Those servers use the database password and the token signing secret, so the damage could reach far beyond one machine. Password login is switched off, but that does not stop an SSH key that is still installed, and these snapshots do not show which keys exist. A script is better than checking by hand because it applies the same rules to every server in the same way, without getting tired or skipping a line. It can be run again after a repair, or every day, to find new differences quickly. The ops notes show why this matters: the removal was to be finished "tomorrow", yet the snapshots from 9 December still show the account. A script only finds what it was written to check, so a person still has to read extras such as the feed jobs on api-02 and decide whether a difference is allowed.
