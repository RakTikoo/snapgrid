"""Timing benchmark for snapgrid's grid search.

Times estimate_grid() over a fixed set of damaged sprites: a small
sprite, a medium one, and a large one (~180x180) built from the same
sprite factory the recovery suites use.  Prints the recovered grid (or
"abstain") next to the seconds taken, so two revisions can be compared
case by case.

Run:  python benchmarks/timing_suite.py
"""
from __future__ import annotations

import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tests"))

import numpy as np
from PIL import Image

from spritefactory import make_sprite  # noqa: E402
from snapgrid.core import AbstainError, SnapError, estimate_grid  # noqa: E402


def upscale(img, factor):
    w, h = img.size
    return img.resize((max(8, round(w * factor)), max(8, round(h * factor))),
                      Image.Resampling.BILINEAR)


def make_cases():
    small = upscale(make_sprite(1), 4.0)
    medium = upscale(make_sprite(4), 4.0)
    large = upscale(make_sprite(4), 5.6)
    return [("small", small), ("medium", medium), ("large", large)]


def outcome(arr):
    try:
        est = estimate_grid([arr])
        return f"grid {est.nx}x{est.ny}"
    except (AbstainError, SnapError):
        return "abstain"


def run(repeats: int = 3):
    for name, dmg in make_cases():
        arr = np.asarray(dmg)
        outcome(arr)  # warm-up
        best = None
        result = None
        for _ in range(repeats):
            t0 = time.perf_counter()
            result = outcome(arr)
            dt = time.perf_counter() - t0
            if best is None or dt < best:
                best = dt
        print(f"{name}: {dmg.size[0]}x{dmg.size[1]} {result} "
              f"best_of_{repeats}={best:.3f}s")


if __name__ == "__main__":
    run()
