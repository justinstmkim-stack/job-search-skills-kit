#!/usr/bin/env python3
"""Let only one scheduled job-search run go at a time. Prints RUN (go ahead) or SKIP (why).

Usage: python3 run_guard.py [job-search folder] [--window-hours 3]

When a computer wakes up after missed runs, several can fire at once. The first one to claim the run goes; the rest
print SKIP and stop. A run also skips while a job search from an earlier run is still going.
Python 3.9+, standard library only, any OS.
"""
import os
import sys
import time


def pid_alive(pid):
    """Is this process still running? (Never signals it: on Windows os.kill would end it.)"""
    if os.name == "nt":
        import ctypes
        k = ctypes.windll.kernel32
        h = k.OpenProcess(0x1000, False, pid)  # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return False
        code = ctypes.c_ulong()
        ok = k.GetExitCodeProcess(h, ctypes.byref(code))
        k.CloseHandle(h)
        return bool(ok) and code.value == 259  # STILL_ACTIVE
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    except OSError:
        return False
    return True


def read_number(path):
    try:
        with open(path) as f:
            return float(f.read().strip() or 0)
    except (OSError, ValueError):
        return 0.0


def main():
    args = sys.argv[1:]
    hours = 3.0
    if "--window-hours" in args:
        i = args.index("--window-hours")
        hours = float(args[i + 1])
        del args[i:i + 2]
    ws = os.path.abspath(args[0] if args else ".")
    if not os.path.exists(os.path.join(ws, "job-search.json")):
        print("SKIP (no job-search.json in %s: is this the job-search folder?)" % ws)
        return
    pid = int(read_number(os.path.join(ws, "search", ".scan.lock")))
    if pid and pid_alive(pid):
        print("SKIP (a job search from an earlier run is still going, pid %d)" % pid)
        return
    last = os.path.join(ws, ".last-run")
    claim = last + ".claim"
    now = time.time()
    try:
        fd = os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        if now - os.path.getmtime(claim) < 600:
            print("SKIP (another run just started)")
            return
        os.remove(claim)  # left behind by a run that crashed
        fd = os.open(claim, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    try:
        started = read_number(last)
        if now - started < hours * 3600:
            print("SKIP (a run started %d min ago)" % ((now - started) // 60))
            return
        with open(last, "w") as f:
            f.write(str(now))
    finally:
        os.close(fd)
        os.remove(claim)
    print("RUN")


if __name__ == "__main__":
    main()
