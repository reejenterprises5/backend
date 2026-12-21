import importlib
import lib

for m in ("scenes_a", "scenes_b", "scenes_c", "scenes_d", "scenes_e"):
    try:
        importlib.import_module(m)
    except ModuleNotFoundError as e:
        if e.name != m:
            raise
out = lib.write()
print(len(out), "scenes written")
