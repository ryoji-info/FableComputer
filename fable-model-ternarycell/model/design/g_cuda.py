# -*- coding: utf-8 -*-
"""g_cuda.py (lane design, second sitting, 27 December 2026): the thinnest layer between Python and the graphics card: compiles a CUDA program with NVIDIA's run-time compiler (the DLL that lies in PyTorch's folder of PY_VENV) and starts it through
the driver's library (nvcuda.dll), both by ctypes.  Nothing is installed and nothing is written outside the calling program's own files.  The processor sleeps while the card works (blocking synchronisation)."""
import ctypes as C
import os
import sys

import numpy as np

LIB = os.path.join(sys.prefix, "Lib", "site-packages", "torch", "lib")
_rtc = None
_cu = None


def rtc():
    global _rtc
    if _rtc is None:
        os.add_dll_directory(LIB)
        _rtc = C.CDLL(os.path.join(LIB, "nvrtc64_120_0.dll"))
        _rtc.nvrtcGetErrorString.restype = C.c_char_p
    return _rtc


def compile_(src, options=("--gpu-architecture=sm_75",), name="g.cu"):
    """machine code (cubin) of a CUDA source; raises with the compiler's log"""
    r = rtc()
    p = C.c_void_p()
    e = r.nvrtcCreateProgram(C.byref(p), src.encode(), name.encode(), 0, None, None)
    if e:
        raise RuntimeError("nvrtcCreateProgram: %s" % r.nvrtcGetErrorString(e).decode())
    op = (C.c_char_p * len(options))(*[o.encode() for o in options])
    e = r.nvrtcCompileProgram(p, len(options), op)
    n = C.c_size_t()
    r.nvrtcGetProgramLogSize(p, C.byref(n))
    log = C.create_string_buffer(n.value + 1)
    r.nvrtcGetProgramLog(p, log)
    if e:
        raise RuntimeError("nvrtcCompileProgram: %s\n%s" % (r.nvrtcGetErrorString(e).decode(), log.value.decode(errors="replace")))
    if r.nvrtcGetCUBINSize(p, C.byref(n)):
        raise RuntimeError("no cubin")
    b = C.create_string_buffer(n.value)
    r.nvrtcGetCUBIN(p, b)
    r.nvrtcDestroyProgram(C.byref(p))
    return b.raw, log.value.decode(errors="replace")


def cu():
    global _cu
    if _cu is None:
        _cu = C.WinDLL("nvcuda.dll")
    return _cu


def ck(e, what):
    if e:
        s = C.c_char_p()
        cu().cuGetErrorName(e, C.byref(s))
        raise RuntimeError("%s: %s" % (what, (s.value or b"?").decode()))


class Dev:
    """one context on the card"""

    def __init__(s):
        k = cu()
        ck(k.cuInit(0), "cuInit")
        s.dev, s.ctx = C.c_int(), C.c_void_p()
        ck(k.cuDeviceGet(C.byref(s.dev), 0), "cuDeviceGet")
        ck(k.cuCtxCreate_v2(C.byref(s.ctx), 0x04, s.dev), "cuCtxCreate")           # 0x04: the processor sleeps while it waits
        s.mem = {}

    def close(s):
        if s.ctx:
            cu().cuCtxDestroy_v2(s.ctx)
            s.ctx = None

    def free_mem(s):
        a, b = C.c_size_t(), C.c_size_t()
        ck(cu().cuMemGetInfo_v2(C.byref(a), C.byref(b)), "cuMemGetInfo")
        return a.value, b.value

    def alloc(s, nbytes):
        d = C.c_uint64()
        ck(cu().cuMemAlloc_v2(C.byref(d), C.c_size_t(max(int(nbytes), 16))), "cuMemAlloc of %.0f MB" % (nbytes / 1e6))
        s.mem[d.value] = nbytes
        return d

    def free(s, d):
        if d.value in s.mem:
            ck(cu().cuMemFree_v2(d), "cuMemFree")
            del s.mem[d.value]

    def up(s, a):
        """numpy array -> new block on the card"""
        a = np.ascontiguousarray(a)
        d = s.alloc(a.nbytes)
        if a.nbytes:
            ck(cu().cuMemcpyHtoD_v2(d, a.ctypes.data_as(C.c_void_p), C.c_size_t(a.nbytes)), "cuMemcpyHtoD")
        return d

    def down(s, d, shape, dtype):
        a = np.empty(shape, dtype)
        ck(cu().cuMemcpyDtoH_v2(a.ctypes.data_as(C.c_void_p), d, C.c_size_t(a.nbytes)), "cuMemcpyDtoH")
        return a

    def zero(s, d, nbytes):
        ck(cu().cuMemsetD8_v2(d, C.c_ubyte(0), C.c_size_t(int(nbytes))), "cuMemsetD8")

    def module(s, image):
        m = C.c_void_p()
        ck(cu().cuModuleLoadData(C.byref(m), image), "cuModuleLoadData")
        return m

    def func(s, mod, name):
        f = C.c_void_p()
        ck(cu().cuModuleGetFunction(C.byref(f), mod, name.encode()), "cuModuleGetFunction")
        return f

    def attr(s, f):
        """registers, shared bytes, largest block of a function"""
        o = {}
        for k, nm in ((0, "max_threads_per_block"), (1, "shared_bytes"), (4, "registers")):
            v = C.c_int()
            ck(cu().cuFuncGetAttribute(C.byref(v), k, f), "cuFuncGetAttribute")
            o[nm] = v.value
        return o

    def launch(s, f, grid, block, *args):
        """args: ctypes values"""
        p = (C.c_void_p * len(args))(*[C.cast(C.pointer(a), C.c_void_p) for a in args])
        ck(cu().cuLaunchKernel(f, grid, 1, 1, block, 1, 1, 0, None, p, None), "cuLaunchKernel")

    def sync(s):
        ck(cu().cuCtxSynchronize(), "cuCtxSynchronize")
