"""Optional Windows-only wrapper for one verifier. Fail closed if the CPU cap cannot be set."""
import ctypes as c
from ctypes import wintypes as t
import os, sys
from pathlib import Path
if os.name != 'nt':
    raise SystemExit('quiet.py requires Windows. The other verifiers are portable.')
k = c.WinDLL("kernel32", use_last_error=True)
def fun(name, res, *args):
    f = getattr(k, name)
    f.restype=res
    f.argtypes=list(args)
    return f
def must(ok):
    if not ok:
        raise c.WinError(c.get_last_error())
get_process=fun('GetCurrentProcess',t.HANDLE)
process=get_process()
must(fun('SetPriorityClass',t.BOOL,t.HANDLE,t.DWORD)(process,0x40))
job=fun('CreateJobObjectW',t.HANDLE,t.LPVOID,t.LPCWSTR)(None,None)
must(job)
class Rate(c.Structure):
    _fields_=[('flags',t.DWORD),('rate',t.DWORD)]
rate=Rate(5,75)
must(fun('SetInformationJobObject',t.BOOL,t.HANDLE,c.c_int,t.LPVOID,t.DWORD)(job,15,c.byref(rate),c.sizeof(rate)))
must(fun('AssignProcessToJobObject',t.BOOL,t.HANDLE,t.HANDLE)(job,process))
out=Rate()
must(fun('QueryInformationJobObject',t.BOOL,t.HANDLE,c.c_int,t.LPVOID,t.DWORD,t.LPVOID)(job,15,c.byref(out),c.sizeof(out),None))
if (out.flags,out.rate)!=(5,75):
    raise RuntimeError('CPU limit not confirmed')
print('Research worker isolated in its own Windows job. Priority=Idle, hard CPU rate 0.75%.',flush=True)
import runpy
root = Path(__file__).resolve().parent
allowed = ('treecheck.py','verify.py','selftest.py','tile.py','variants.py')
if len(sys.argv) < 2:
    sys.argv.append('treecheck.py')
if sys.argv[1] not in allowed:
    raise SystemExit('Choose one of the included verification programs')
sys.argv = [str(root/sys.argv[1])] + sys.argv[2:]
runpy.run_path(sys.argv[0], run_name='__main__')
