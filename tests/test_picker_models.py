"""picker_models: a stale Refresh-models cache never hides built-in models."""
from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from backend import specs


class TestPickerModels(unittest.TestCase):
    def test_a_stale_cache_does_not_hide_new_built_ins(self):
        stale = {"claude": [["claude-fable-5", "Fable 5"], ["opus@400k", "Opus 400k"]]}
        ids = [m[0] for m in specs.picker_models("claude", {}, stale)]
        self.assertEqual(ids[0], specs.BACKENDS["claude"].default_models[0][0])
        for mid, _label in specs.BACKENDS["claude"].default_models:
            self.assertIn(mid, ids)
        # Ids only the cache knows are kept, after the built-ins, once.
        self.assertEqual(ids[-1], "opus@400k")
        self.assertEqual(ids.count("claude-fable-5"), 1)

    def test_the_models_setting_wins_outright(self):
        mine = {"claude": [["opus", "Mine"]]}
        self.assertEqual(specs.picker_models("claude", mine, {}), [["opus", "Mine"]])

    def test_no_cache_gives_the_built_ins(self):
        self.assertEqual(
            specs.picker_models("pi", {}, {}),
            [list(m) for m in specs.BACKENDS["pi"].default_models])

    def test_unknown_backend_falls_back_to_the_cache(self):
        cached = {"nope": [["x", "X"]]}
        self.assertEqual(specs.picker_models("nope", {}, cached), [["x", "X"]])

    def test_a_missing_or_broken_cache_file_reads_as_empty(self):
        self.assertEqual(specs._load_cached_models("/nonexistent/x.json"), {})
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            f.write("{not json")
        try:
            self.assertEqual(specs._load_cached_models(f.name), {})
        finally:
            os.unlink(f.name)
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump({"pi": [["a", "A"]]}, f)
        try:
            self.assertEqual(specs._load_cached_models(f.name), {"pi": [["a", "A"]]})
        finally:
            os.unlink(f.name)


if __name__ == "__main__":
    unittest.main()
