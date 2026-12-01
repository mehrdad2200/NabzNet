"""Mirror mutable module-level settings (theme colors, language, units) into every module that imported them.

`from nabznet.theme import TEAL` copies the value, so a later `set_style()` would leave stale copies elsewhere.
Functions that change such globals are decorated with ``@publishes(...)`` which re-exports the new values.
"""
import functools
import sys


def publish(src_globals, names):
    prefix = __name__.split(".")[0] + "."
    for mod_name, mod in list(sys.modules.items()):
        if mod is None or not mod_name.startswith(prefix):
            continue
        d = mod.__dict__
        if d is src_globals:
            continue
        for n in names:
            if n in d and n in src_globals:
                d[n] = src_globals[n]


def publishes(*names):
    def deco(fn):
        @functools.wraps(fn)
        def wrapper(*a, **k):
            r = fn(*a, **k)
            publish(fn.__globals__, names)
            return r
        return wrapper
    return deco
