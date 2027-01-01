# -*- coding: utf-8 -*-
"""Run one command while holding the lock of the graphics processor, so that only one job uses it at a time.

usage:  python with_gpu.py <tag> <command> [arguments ...]

Waits until no other job holds the lock (looks every 5 s, prints one line per 10 min), writes the lock, runs the command with the same
standard output and error, and removes the lock when the command ends, however it ends.  A lock whose process no longer exists is taken
over.  The exit code is the command's.  Orchestrating session, 23 December 2026.

Taking turns (added 23 December 2026, 12:45 JST).  The group of a job is its tag up to the first "_" (first2_tune_1 -> first2).  When a
job ends, its group leaves the card to the other groups for TURN seconds: a new job of the same group does not take the lock in that
time.  So a driver that starts its next job at once no longer passes over a job of another group that has been waiting.  If nobody
else wants the card, the same group goes on after TURN seconds.  Reason: the first version looked at the lock every 20 s only, and the
second code's driver took the lock again 1 s after its own job had ended, while a job of the first code had waited for 14 minutes.
"""
import ctypes
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
LOCK = os.path.join(HERE, "gpu.lock")
LAST = os.path.join(HERE, "gpu.last")
TURN = 30.0                     # longer than the 20 s at which jobs started with the first version look at the lock
LOOK = 5


def alive(pid):
    """True if a process with this id exists.  (os.kill(pid, 0) must not be used on Windows: it ends the process.)"""
    k = ctypes.windll.kernel32
    h = k.OpenProcess(0x1000, False, int(pid))              # PROCESS_QUERY_LIMITED_INFORMATION
    if not h:
        return False
    code = ctypes.c_ulong()
    ok = k.GetExitCodeProcess(h, ctypes.byref(code))
    k.CloseHandle(h)
    return bool(ok) and code.value == 259                   # STILL_ACTIVE


def group(tag):
    return str(tag).split("_")[0]


def write_last(tag, when):
    """note which group had the card last and when it let go; never stops the job if the note cannot be written"""
    try:
        tmp = LAST + ".%d.tmp" % os.getpid()
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(dict(group=group(tag), tag=tag, released=when, at=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(when))), f)
        os.replace(tmp, LAST)
    except OSError:
        pass


def my_turn(tag):
    """False for TURN seconds after a job of the same group has ended (or after the first job under this rule has arrived)."""
    try:
        last = json.load(open(LAST, encoding="utf-8"))
        g, t = last.get("group"), float(last.get("released", 0.0))
    except FileNotFoundError:
        # first job under this rule: a job that was started with the first version may be waiting and leaves no note; give it the turn
        write_last(tag, time.time())
        return False
    except Exception:
        return True                                         # note being written just now, or unreadable: do not hold anybody up
    return g != group(tag) or time.time() - t >= TURN


def take(tag):
    waited, told = 0, False
    while True:
        if os.path.exists(LOCK):
            try:
                held = json.load(open(LOCK, encoding="utf-8"))
            except Exception:
                held = None                                 # being written or removed just now
            if held and not alive(held.get("pid", -1)):
                try:
                    os.remove(LOCK)
                    print("with_gpu: took over a lock left by %s (process %s gone)" % (held.get("tag"), held.get("pid")), flush=True)
                except OSError:
                    pass
                continue
            if waited % 600 == 0:
                print("with_gpu: %s waits for the graphics processor, held by %s" % (tag, held and held.get("tag")), flush=True)
        elif my_turn(tag):
            try:
                fd = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, json.dumps(dict(pid=os.getpid(), tag=tag, since=time.strftime("%Y-%m-%d %H:%M:%S"))).encode())
                os.close(fd)
                return
            except FileExistsError:
                continue                                    # another job was faster; look again
        elif not told:
            print("with_gpu: %s leaves the graphics processor to other waiting jobs for up to %.0f s (a job of its group has just had it)" % (tag, TURN), flush=True)
            told = True
        time.sleep(LOOK)
        waited += LOOK


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    take(sys.argv[1])
    t0 = time.time()
    try:
        code = subprocess.call(sys.argv[2:])
    finally:
        write_last(sys.argv[1], time.time())                # before the lock goes, so that nobody sees a free lock with an old note
        try:
            os.remove(LOCK)
        except OSError:
            pass
    print("with_gpu: %s held the graphics processor for %.0f s, exit code %s" % (sys.argv[1], time.time() - t0, code), flush=True)
    sys.exit(code)
