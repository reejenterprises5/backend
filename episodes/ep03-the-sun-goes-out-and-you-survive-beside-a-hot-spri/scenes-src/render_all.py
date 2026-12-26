"""Full render with the pipeline's own renderer, but without its state.json log line.

    pipeline/heavy.sh python3 EP/scenes-src/render_all.py [--only p003 --force]"""
import sys
from pathlib import Path

EP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(EP.parent.parent / "pipeline"))
import render_scenes  # noqa: E402

render_scenes.log_event = lambda *a, **k: None
sys.argv = ["render_scenes.py", str(EP), *sys.argv[1:]]
render_scenes.main()
