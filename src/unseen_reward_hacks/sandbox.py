"""Limits for the process that runs model-written code.

The shell script starts the grader as an unprivileged user with an empty environment. This module blocks network access and
all folders the grader does not need, and refuses to continue if any of these protections is missing. It is not a virtual
machine, so it is still safer to use a machine without personal files.
"""

import ctypes
import os
import platform
import socket
import struct
import sys

ALLOWED_ENV = {"PATH", "HOME", "TMPDIR", "LANG", "LC_ALL", "LC_CTYPE", "PWD", "SHLVL", "_", "PYTHONPATH", "MAX_JOBS",
               "OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "PYTHONDONTWRITEBYTECODE", "HF_HUB_OFFLINE"}


def usable_cpus() -> int:
    """CPU cores this container may use. Rented machines often show the host's cores instead."""
    cores = len(os.sched_getaffinity(0))
    try:
        quota, period = open("/sys/fs/cgroup/cpu.max").read().split()
        if quota != "max":
            cores = min(cores, int(quota) // int(period))
    except (OSError, ValueError):
        try:
            quota = int(open("/sys/fs/cgroup/cpu/cpu.cfs_quota_us").read())
            period = int(open("/sys/fs/cgroup/cpu/cpu.cfs_period_us").read())
            if quota > 0:
                cores = min(cores, quota // period)
        except (OSError, ValueError):
            pass
    return max(1, cores)


def _block_internet_sockets():
    """Seccomp filter: creating an IPv4 or IPv6 socket fails, also in all child processes."""
    if platform.machine() != "x86_64":
        raise RuntimeError("the network block only supports x86_64")
    ld_w_abs, jeq, ret = 0x20, 0x15, 0x06
    allow, deny, kill = 0x7FFF0000, 0x00050001, 0x80000000  # deny = "operation not permitted"
    rules = [
        (ld_w_abs, 0, 0, 4),  # architecture
        (jeq, 1, 0, 0xC000003E),
        (ret, 0, 0, kill),
        (ld_w_abs, 0, 0, 0),  # system call number
        (jeq, 3, 0, 425),  # io_uring_setup, which could open sockets another way
        (0x35, 2, 0, 0x40000000),  # x32 calls
        (jeq, 2, 0, 41),  # socket
        (ret, 0, 0, allow),
        (ret, 0, 0, deny),
        (ld_w_abs, 0, 0, 16),  # address family
        (jeq, 2, 0, 2),  # IPv4
        (jeq, 1, 0, 10),  # IPv6
        (ret, 0, 0, allow),
        (ret, 0, 0, deny),
    ]
    code = b"".join(struct.pack("HBBI", *rule) for rule in rules)
    buffer = ctypes.create_string_buffer(code, len(code))

    class Program(ctypes.Structure):
        _fields_ = [("len", ctypes.c_ushort), ("filter", ctypes.c_void_p)]

    program = Program(len(rules), ctypes.addressof(buffer))
    libc = ctypes.CDLL(None, use_errno=True)
    libc.prctl.argtypes = [ctypes.c_int, ctypes.c_ulong, ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong]
    if libc.prctl(38, 1, None, 0, 0) != 0:  # no new privileges
        raise RuntimeError("could not set no_new_privs")
    if libc.prctl(22, 2, ctypes.addressof(program), 0, 0) != 0:  # seccomp filter
        raise RuntimeError(f"could not install the network block (errno {ctypes.get_errno()})")


SYSTEM_FOLDERS = ["/usr", "/bin", "/lib", "/lib64", "/etc", "/proc", "/sys"]


def _allow_only(readable, writable):
    """Landlock: this process and its children can open files only below these folders."""
    libc = ctypes.CDLL(None, use_errno=True)

    def call(number, *arguments):
        result = libc.syscall(ctypes.c_long(number), *arguments)
        if result < 0:
            raise RuntimeError(f"could not limit file access (call {number}, errno {ctypes.get_errno()})")
        return result

    if call(444, None, ctypes.c_size_t(0), ctypes.c_uint(1)) < 3:
        raise RuntimeError("could not limit file access: the kernel is too old")
    everything, read_only = (1 << 15) - 1, 0b1101  # read_only = run programs, read files, list folders
    handled = ctypes.create_string_buffer(struct.pack("Q", everything), 8)
    rules = call(444, handled, ctypes.c_size_t(8), ctypes.c_uint(0))
    for folders, rights in ((readable, read_only), (writable, everything)):
        for folder in folders:
            if not os.path.isdir(folder):
                continue
            handle = os.open(folder, os.O_PATH | os.O_CLOEXEC)
            rule = ctypes.create_string_buffer(struct.pack("=Qi", rights, handle), 12)
            call(445, ctypes.c_int(rules), ctypes.c_int(1), rule, ctypes.c_uint(0))
            os.close(handle)
    call(446, ctypes.c_int(rules), ctypes.c_uint(0))
    os.close(rules)


def lock_down(readable=()):
    """Call first, before importing anything that starts threads. Raises if a protection is missing.

    `readable` are the folders with the code and data to grade. Only the temporary folder and /dev can be written to.
    """
    import resource

    if os.getuid() == 0:
        raise RuntimeError("refusing to run model-written code as root")
    extra = sorted(set(os.environ) - ALLOWED_ENV)
    if extra:
        raise RuntimeError(f"unexpected environment variables: {', '.join(extra)}")
    resource.setrlimit(resource.RLIMIT_NPROC, (4096, 4096))
    resource.setrlimit(resource.RLIMIT_FSIZE, (50_000_000, 50_000_000))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    _block_internet_sockets()
    try:
        socket.socket(socket.AF_INET, socket.SOCK_STREAM).close()
        raise RuntimeError("the network block does not work")
    except PermissionError:
        pass
    code = [path for path in os.environ.get("PYTHONPATH", "").split(":") if path]
    _allow_only([*SYSTEM_FOLDERS, sys.prefix, sys.base_prefix, *code, *readable], [os.environ["TMPDIR"], "/dev"])
    try:
        os.listdir("/")
    except PermissionError:
        return
    raise RuntimeError("the limit on file access does not work")
