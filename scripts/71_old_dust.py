#!/usr/bin/env python3
"""After the fact, not in PLAN.md: does villa PR #2384 (30.10-22.11.2026, after the published tracks of July) explain the extra tracks of S3?
Runs the patched extractor with the skeletonizer's dust threshold as it was before that PR.   71_old_dust.py [extract options]"""
import sys; sys.path.insert(0, "."); import extract_surface_tracks as e
now = e.skeletonize_kwargs
e.skeletonize_kwargs = lambda: dict(now(), dust_threshold=e.dust_threshold)
if __name__ == "__main__": e.main(sys.argv[1:])
