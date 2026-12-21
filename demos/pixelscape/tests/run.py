"""Run the Lua test suite using Lua 5.4 (CLI or Linux shared library)."""
import ctypes as c
import ctypes.util
import shutil
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
import os
os.chdir(ROOT)
exe = shutil.which("lua5.4")
if exe:
    raise SystemExit(subprocess.call([exe, "tests/demo.lua"]))
lib = ctypes.util.find_library("lua5.4")
if not lib:
    raise SystemExit("Install Lua 5.4 or its shared library")
lua = c.CDLL(lib)
lua.luaL_newstate.restype = c.c_void_p
lua.luaL_openlibs.argtypes = [c.c_void_p]
lua.luaL_loadfilex.argtypes = [c.c_void_p, c.c_char_p, c.c_char_p]
lua.lua_pcallk.argtypes = [c.c_void_p, c.c_int, c.c_int, c.c_int, c.c_longlong, c.c_void_p]
lua.lua_tolstring.argtypes = [c.c_void_p, c.c_int, c.c_void_p]
lua.lua_tolstring.restype = c.c_char_p
lua.lua_close.argtypes = [c.c_void_p]
state = lua.luaL_newstate()
if not state:
    raise SystemExit("Lua initialization failed")
try:
    lua.luaL_openlibs(state)
    rc = lua.luaL_loadfilex(state, b"tests/demo.lua", None) or lua.lua_pcallk(state, 0, 0, 0, 0, None)
    if rc:
        raise SystemExit(lua.lua_tolstring(state, -1, None).decode())
finally:
    lua.lua_close(state)
