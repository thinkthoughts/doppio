# Runbook: larger-host acceptance, 001A3

**For review. Nothing has been provisioned.** Every step here is run by Dan. Limits: **12 hours** from creating the server to deleting it, and **€40**.

| | |
|---|---|
| Host | Hetzner Cloud CCX53: 32 vCPU, 128 GB RAM, 600 GB disk |
| Place and system | Helsinki (`hel1`), Ubuntu 24.04 |
| Price read on 2026-12-24 | €0.7267 an hour in Helsinki, before VAT: about **€8.72** for 12 hours. Nuremberg about €10.26 |
| Expected run | 5–7 hours; the script stops itself after 10.5 |
| Gates | A4, A5, A6d at 100 cases per form, A6f |
| Outside | A7, 001B |

Hetzner bills a server until it is **deleted**. Switching it off keeps the bill running, and part hours are rounded up. See its [billing FAQ](https://docs.hetzner.com/cloud/billing/faq/).

`COMMIT` below is the research commit you approve for the run. Use the full hash.

## 0. Before the day

1. In the Hetzner console, check the limit for dedicated vCPUs. CCX53 needs 32. Hetzner handles limit requests by hand in business hours, so ask early.
2. On the Mac: `brew install hcloud`, then `hcloud context create rlt-dop`. It asks for an API token from the console; type it there and nowhere else.
3. Check the type, price and location:
   ```bash
   hcloud server-type describe ccx53
   ```
   Go on only if `hel1` is offered and the hourly price keeps 12 hours under €40.

## 1. Create the host (Mac)

```bash
cd ~ && git clone --branch rlt-dop-001a https://github.com/thinkthoughts/doppio rlt-dop-replay
cd rlt-dop-replay && git checkout --detach COMMIT && cd ~

ls ~/.ssh/id_ed25519.pub || ssh-keygen -t ed25519
hcloud ssh-key create --name rlt-dop --public-key-from-file ~/.ssh/id_ed25519.pub
hcloud firewall create --name rlt-dop-ssh
hcloud firewall add-rule rlt-dop-ssh --direction in --protocol tcp --port 22 --source-ips "$(curl -4 -fsS https://api.ipify.org)/32"

date                                   # the 12 hours start here
hcloud server create --name rlt-dop-001a3 --type ccx53 --image ubuntu-24.04 --location hel1 \
  --ssh-key rlt-dop --firewall rlt-dop-ssh --label study=rlt-dop-001a
IP=$(hcloud server ip rlt-dop-001a3); echo "$IP"
```

**Set an alarm for 11 hours from now**, with the text "delete rlt-dop-001a3".

If the create step says that the type is unavailable, stop there; nothing is billed. Nuremberg (`nbg1`) is the approved size at a higher price, still under the ceiling.

## 2. Set up the host (as root, once)

```bash
ssh root@"$IP" 'bash -s' <<'EOF'
set -e
export DEBIAN_FRONTEND=noninteractive
apt-get update -q
apt-get install -y -q git curl python3 gcc g++ make tar xz-utils zstd gzip util-linux binutils llvm tmux
adduser --disabled-password --gecos "" rlt
install -d -m 700 -o rlt -g rlt /home/rlt/.ssh
install -m 600 -o rlt -g rlt /root/.ssh/authorized_keys /home/rlt/.ssh/authorized_keys
{ date -u +%FT%TZ; sysctl vm.mmap_rnd_bits kernel.randomize_va_space vm.overcommit_memory vm.max_map_count; } > /home/rlt/rlt-host-settings.txt
chown rlt:rlt /home/rlt/rlt-host-settings.txt; cat /home/rlt/rlt-host-settings.txt
EOF
```

These are readings and package installs. No kernel setting is changed.

## 3. Get the script and check the host (as `rlt`)

```bash
ssh rlt@"$IP"
git clone --branch rlt-dop-001a https://github.com/thinkthoughts/doppio ~/doppio
cd ~/doppio && git checkout --detach COMMIT && git rev-parse HEAD
bash research/rlt-dop-001/001A/replay/replay.sh --work ~/replay --preflight
```

Go on only after `preflight: ok`. It checks threads, memory, disk, tools, Python 3.12, system limits, the pinned commit and the downloads. If it stops, go to step 7.

## 4. Run

```bash
tmux new -s replay
cd ~/doppio && bash research/rlt-dop-001/001A/replay/replay.sh --work ~/replay
```

Leave tmux with `Ctrl-b`, then `d`. Come back with `tmux attach -t replay`. The run survives a lost connection.

| Stage | Gate | Expected |
|---|---|---|
| Lean, binutils, scratch clone, small-file check | | 10 min |
| `check.sh` from nothing, with the Lean kernel | A5, first half of A4 | 3–6 h |
| Our own reading of the export | A4 | 15 min |
| Byte layer | A6f | unmeasured |
| Forms test, 100 cases per form | A6d | unmeasured at 32 threads; about 2 h of work at 2 threads |
| Doppio on its own proof, sealed | corroboration only | 30 min |

## 5. Fetch the evidence while it runs (Mac, second window)

```bash
IP=$(hcloud server ip rlt-dop-001a3)
bash ~/rlt-dop-replay/research/rlt-dop-001/001A/replay/fetch.sh rlt@"$IP" /home/rlt/replay ~/rlt-dop-evidence every 600
```

Each finished stage is sealed into an archive of its own. The script copies each one, checks its digest, manifest and files, and ends with `final archive is here and checked`. The 11 GB export stays on the host; its digest is in the evidence.

## 6. If something interrupts it

First look at `bash research/rlt-dop-001/001A/replay/replay.sh --work ~/replay --status`.

| What happened | What to do | Effect on A4 |
|---|---|---|
| Lost connection | `tmux attach -t replay` | none |
| Stopped or rebooted, 7 hours or more left | `replay.sh --work ~/replay --resume --fresh` | builds again from nothing: PASS is possible |
| Stopped or rebooted, less time left | `replay.sh --work ~/replay --resume` | `RESUMED`: you decide |
| con-leche silent for 90 minutes | nothing: the script stops it and tries once more with one worker, as upstream advises | `RESUMED`: you decide |
| "a process left by one still uses" | wait, or stop the processes it names, then resume | as above |
| `DEVIATION` | fetch, then stop. Keep everything | deviation |
| Time runs out | the script seals what it has | gates without a result stay outstanding |

Finished stages are kept, and earlier attempts stay in the evidence. The 10.5 hours count from the first start, also after a resume.

## 7. Delete the host — by hour 12, whatever the result

1. On the Mac, fetch a last time and look for `checked:` beside the newest archive:
   ```bash
   bash ~/rlt-dop-replay/research/rlt-dop-001/001A/replay/fetch.sh rlt@"$IP" /home/rlt/replay ~/rlt-dop-evidence
   ls -l ~/rlt-dop-evidence; cat ~/rlt-dop-evidence/seals.tsv
   ```
2. Delete the server. This cannot be undone, and it ends the billing:
   ```bash
   hcloud server delete rlt-dop-001a3
   hcloud server list && hcloud primary-ip list && hcloud volume list
   ```
   All three lists should be free of this run.
3. Remove `rlt-dop-ssh` and `rlt-dop` (firewall and key) if you have no more use for them, and revoke the API token in the console.
4. Send me the newest archive and its two digests. I verify it and reconcile the gates.

If the evidence is incomplete at hour 12, delete the host anyway. A second attempt is a new decision under the same ceiling.

## How to read the end

| Exit | Meaning |
|---|---|
| 0 | A4, A5, A6d and A6f all PASS on that host |
| 1 | a gate deviates |
| 2 | the host or a download is not as required |
| 3 | unfinished, or a gate needs the reviewer: INCONCLUSIVE, RESUMED, NOT_RUN |

Exit 0 is a result for the reviewer. It is neither the acceptance of 001A nor an RLT-RV-admitted PASS.
