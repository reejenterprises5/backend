"""Build scenes.json from the chapter files: python3 gen.py"""
import importlib
from pathlib import Path

import lib

for f in sorted(Path(__file__).parent.glob("ch*.py")):
    importlib.import_module(f.stem)
print(len(lib.write()), "scenes written")
