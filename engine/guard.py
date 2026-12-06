"""Resource guard for the portable Qwen4 engine: starts one child process and stops it when a limit is crossed.

    python guard.py --ram-stop-mib 3072 --gpu-temp-c 80 -- bin/basalt.exe serve --config runtime/router.json --python ...

Why it exists: a 38 GB pack on a 32 GB machine lives inside the operating system's commit limit, not only inside
VRAM. The engine reserves host memory for itself (--ram-reserve-mib, --vram-reserve-mib in router.json); this guard
is the outer loop that watches the whole machine and stops the server instead of letting Windows start killing
whatever it likes. Standard library only: ctypes for memory, nvidia-smi for the cards. Nothing here changes system
settings, the pagefile, the driver or any security feature.

Limits, all overridable on the command line:
  --ram-stop-mib    free physical RAM below which the engine is stopped (default 3072 MiB)
  --ram-warn-mib    free physical RAM below which a warning is logged (default 4096 MiB)
  --commit-percent  commit charge, as a share of the commit limit, at which the engine is stopped (default 85)
  --gpu-temp-c      any card at or above this temperature stops the engine (default 80 C)
"""
from __future__ import annotations

import argparse
import ctypes
import importlib.util
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

CREATE_NEW_PROCESS_GROUP = 0x00000200
MIB = 1 << 20
PACKAGES = ("numpy", "jinja2", "regex", "yaml", "tqdm", "PIL", "pypdf", "psutil")


class MemoryStatusEx(ctypes.Structure):
    _fields_ = [
        ("dwLength", ctypes.c_ulong),
        ("dwMemoryLoad", ctypes.c_ulong),
        ("ullTotalPhys", ctypes.c_ulonglong),
        ("ullAvailPhys", ctypes.c_ulonglong),
        ("ullTotalPageFile", ctypes.c_ulonglong),
        ("ullAvailPageFile", ctypes.c_ulonglong),
        ("ullTotalVirtual", ctypes.c_ulonglong),
        ("ullAvailVirtual", ctypes.c_ulonglong),
        ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
    ]


def memory() -> dict:
    """Physical RAM available and the commit charge, in MiB, from one Win32 call."""
    status = MemoryStatusEx()
    status.dwLength = ctypes.sizeof(status)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status)):
        raise OSError("GlobalMemoryStatusEx failed")
    limit = status.ullTotalPageFile // MIB
    used = (status.ullTotalPageFile - status.ullAvailPageFile) // MIB
    return {"ram_available_mib": status.ullAvailPhys // MIB,
            "commit_used_mib": used, "commit_limit_mib": limit,
            "commit_percent": round(100.0 * used / limit, 2) if limit else 0.0}


def gpus() -> list:
    """Per-card temperature, VRAM and utilisation as nvidia-smi reports them; [] when it is not installed."""
    try:
        done = subprocess.run(
            ["nvidia-smi", "--query-gpu=index,temperature.gpu,memory.used,memory.total,utilization.gpu",
             "--format=csv,noheader,nounits"],
            capture_output=True, text=True, timeout=15)
    except (OSError, subprocess.SubprocessError):
        return []
    cards = []
    for line in done.stdout.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 5:
            continue
        try:
            cards.append({"index": int(parts[0]), "temp_c": int(parts[1]), "vram_used_mib": int(parts[2]),
                          "vram_total_mib": int(parts[3]), "util_pct": int(parts[4])})
        except ValueError:
            continue
    return cards


def sample() -> dict:
    row = memory()
    cards = gpus()
    row["gpu"] = cards
    row["gpu_temp_c"] = max([c["temp_c"] for c in cards], default=None)
    return row


def stamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def check(row: dict, args) -> tuple:
    """(reason, severity): "stop", "warn" or None. One sample is enough to stop, by design."""
    if row["ram_available_mib"] < args.ram_stop_mib:
        return (f"free RAM {row['ram_available_mib']} MiB is below the {args.ram_stop_mib} MiB floor", "stop")
    if row["commit_percent"] >= args.commit_percent:
        return (f"commit charge {row['commit_percent']:.2f}% reached the {args.commit_percent:g}% ceiling", "stop")
    if row["gpu_temp_c"] is not None and row["gpu_temp_c"] >= args.gpu_temp_c:
        return (f"GPU {row['gpu_temp_c']} C reached the {args.gpu_temp_c} C limit", "stop")
    if row["ram_available_mib"] < args.ram_warn_mib:
        return (f"free RAM {row['ram_available_mib']} MiB is below the {args.ram_warn_mib} MiB warning line", "warn")
    return (None, None)


def kill_tree(pid: int) -> None:
    """Stop the child and everything it started: the engine is a launcher process with a server under it."""
    subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, text=True)


def preflight(args) -> int:
    row = sample()
    print(json.dumps(row, indent=2))
    reason, _ = check(row, args)
    print("guard:", reason or "limits are clear")
    missing = [name for name in PACKAGES if importlib.util.find_spec(name) is None]
    print("python packages missing:", ", ".join(missing) if missing else "none")
    if not row["gpu"]:
        print("nvidia-smi: not found (the engine needs an NVIDIA driver with CUDA 13 support)")
    return 0 if not missing and row["gpu"] else 1


def run(args) -> int:
    root = Path(__file__).resolve().parent
    logs = Path(args.log_dir) if args.log_dir else root / "logs" / datetime.now().strftime("%Y%m%d-%H%M%S")
    logs.mkdir(parents=True, exist_ok=True)
    guard_log = (logs / "guard.log").open("a", encoding="utf-8", buffering=1)

    def log(message: str) -> None:
        line = f"{stamp()} {message}"
        print(line, flush=True)
        guard_log.write(line + "\n")

    row = sample()
    reason, _ = check(row, args)
    log(f"limits: ram stop {args.ram_stop_mib} MiB, ram warn {args.ram_warn_mib} MiB, "
        f"commit {args.commit_percent:g}%, GPU {args.gpu_temp_c} C, interval {args.interval:g}s")
    log(f"start: free RAM {row['ram_available_mib']} MiB, commit {row['commit_percent']:.2f}%"
        + (f", GPU {row['gpu_temp_c']} C" if row["gpu_temp_c"] is not None else ", no nvidia-smi"))
    if reason:
        log("refused to start: " + reason)
        return 2
    if not row["gpu"]:
        log("warning: nvidia-smi was not found; GPU temperature is not being watched")

    engine_log = (logs / "engine.log").open("wb")
    child = subprocess.Popen(args.command, cwd=str(root), stdout=engine_log, stderr=subprocess.STDOUT,
                             creationflags=CREATE_NEW_PROCESS_GROUP)
    log(f"engine started: pid {child.pid}")
    reason = None
    warned = False
    try:
        while child.poll() is None:
            time.sleep(args.interval)
            row = sample()
            reason, severity = check(row, args)
            if severity == "stop":
                break
            if severity == "warn" and not warned:
                log("warning: " + str(reason))
                warned = True
            elif severity is None:
                warned = False
            if args.verbose:
                extra = (f", GPU {row['gpu_temp_c']} C, VRAM {max(c['vram_used_mib'] for c in row['gpu'])} MiB"
                         if row["gpu"] else "")
                log(f"free RAM {row['ram_available_mib']} MiB, commit {row['commit_percent']:.2f}%" + extra)
    except KeyboardInterrupt:
        reason = "interrupted"
    if child.poll() is None:
        log(f"stopping: {reason}")
        kill_tree(child.pid)
        try:
            child.wait(timeout=30)
        except subprocess.TimeoutExpired:
            pass
    engine_log.close()
    code = child.returncode if child.returncode is not None else 1
    summary = {"stopped_by_guard": bool(reason and reason != "interrupted"), "reason": reason,
               "exit_code": code, "log_dir": str(logs), "last_sample": sample()}
    (logs / "status.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    guard_log.write(f"{stamp()} engine exited with {code}" + (f" ({reason})" if reason else "") + "\n")
    guard_log.write(f"{stamp()} logs: {logs}\n")
    print(f"engine exited with {code}" + (f" ({reason})" if reason else ""))
    print(f"logs: {logs}")
    return 3 if summary["stopped_by_guard"] else code


def main() -> int:
    parser = argparse.ArgumentParser(description="Start the engine under the machine's limits.")
    parser.add_argument("--ram-stop-mib", type=int, default=3072)
    parser.add_argument("--ram-warn-mib", type=int, default=4096)
    parser.add_argument("--commit-percent", type=float, default=85.0)
    parser.add_argument("--gpu-temp-c", type=int, default=80)
    parser.add_argument("--interval", type=float, default=2.0)
    parser.add_argument("--log-dir")
    parser.add_argument("--verbose", action="store_true")
    parser.add_argument("--check", action="store_true", help="print the limits and the machine's state, then exit")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="-- command and arguments to supervise")
    args = parser.parse_args()
    if args.command and args.command[0] == "--":
        args.command = args.command[1:]
    if args.check:
        return preflight(args)
    if not args.command:
        parser.error("give a command after --")
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
