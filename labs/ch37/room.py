"""Run a program in a small room, in which it may hold only so many megabytes.

    python room.py 100 all_at_once.py orders.csv

The computer that does the night's work is smaller than yours. This lets you see what happens there, without harm.
You do not need to understand this file. Linux and Windows have a way to set such a limit, and it uses that.
"""

import os
import runpy
import sys
import threading
import time

MB = 1024 * 1024
SIZES = [25, 50, 100, 200, 400, 800, 1600, 3200]


def windows() -> tuple:
    """Return what this file needs from Windows."""
    import ctypes
    from ctypes import wintypes

    class Job(ctypes.Structure):
        _fields_ = [("times", ctypes.c_int64 * 2), ("flags", wintypes.DWORD), ("more", ctypes.c_size_t * 2),
                    ("count", wintypes.DWORD), ("cores", ctypes.c_size_t), ("order", wintypes.DWORD * 2),
                    ("traffic", ctypes.c_uint64 * 6), ("room", ctypes.c_size_t), ("rest", ctypes.c_size_t * 3)]

    class Held(ctypes.Structure):
        _fields_ = [("size", wintypes.DWORD), ("faults", wintypes.DWORD), ("numbers", ctypes.c_size_t * 8)]

    system = ctypes.WinDLL("kernel32", use_last_error=True)
    system.CreateJobObjectW.restype = system.GetCurrentProcess.restype = wintypes.HANDLE
    system.SetInformationJobObject.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    system.AssignProcessToJobObject.argtypes = [wintypes.HANDLE, wintypes.HANDLE]
    system.K32GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.c_void_p, wintypes.DWORD]
    return ctypes, system, Job, Held


def held() -> int:
    """Return the most memory that this program has held so far."""
    if sys.platform == "win32":
        ctypes, system, _, kind = windows()
        found = kind(size=ctypes.sizeof(kind))
        system.K32GetProcessMemoryInfo(system.GetCurrentProcess(), ctypes.byref(found), found.size)
        return found.numbers[0]
    if sys.platform == "linux":
        with open("/proc/self/status", encoding="utf-8") as file:
            return next(int(line.split()[1]) * 1024 for line in file if line.startswith("VmHWM"))
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss


def watch(size: int) -> None:
    """On a Mac there is no wall, so somebody stands at the door and looks."""
    while held() < size:
        time.sleep(0.05)
    print("MemoryError: the room is full", file=sys.stderr, flush=True)
    os._exit(1)


def build_walls(size: int) -> None:
    """From here on, this program gets no more than so many bytes."""
    if sys.platform == "win32":
        ctypes, system, kind, _ = windows()
        job = system.CreateJobObjectW(None, None)
        limit = kind(flags=0x100, room=size)
        if not (system.SetInformationJobObject(job, 9, ctypes.byref(limit), ctypes.sizeof(limit))
                and system.AssignProcessToJobObject(job, system.GetCurrentProcess())):
            raise ctypes.WinError(ctypes.get_last_error())
    elif sys.platform == "darwin":
        threading.Thread(target=watch, args=(size,), daemon=True).start()
    else:
        import resource
        resource.setrlimit(resource.RLIMIT_DATA, (size, size))


def main(words: list[str]) -> int:
    """Run the program, and say how much room it needed."""
    build_walls(int(words[0]) * MB)
    sys.argv = words[1:]
    sys.path.insert(0, os.path.dirname(os.path.abspath(words[1])))
    try:
        runpy.run_path(words[1], run_name="__main__")
    except MemoryError:
        print("MemoryError: the room is full", file=sys.stderr)
        return 1
    except SystemExit as end:
        if end.code:
            raise
    sys.stdout.flush()
    print(f"(it never held {next(size for size in SIZES if held() < size * MB)} MB)")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1:]))
