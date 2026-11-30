import lib
import scenes_a  # noqa
try:
    import scenes_b  # noqa
except ModuleNotFoundError as e:
    if e.name != "scenes_b": raise
try:
    import scenes_c  # noqa
except ModuleNotFoundError as e:
    if e.name != "scenes_c": raise
out = lib.write()
print(len(out), "scenes written")
