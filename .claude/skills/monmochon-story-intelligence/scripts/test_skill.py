#!/usr/bin/env python3
"""Small regression suite for Monmochon helper scripts. Run: python scripts/test_skill.py"""
import importlib.util
import tempfile
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parent

def load(name, filename):
    spec = importlib.util.spec_from_file_location(name, BASE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

stats = load("script_stats", "script_stats.py")
scorer = load("score_topic", "score_topic.py")
archive = load("archive_index", "archive_index.py")

class ScriptStatsTests(unittest.TestCase):
    def test_common_bengali_words_not_flagged_as_archaic(self):
        result = stats.analyse("এটি একটি মানুষের গল্প।", 125, [])
        self.assertEqual(result["written_register_tokens"], {})

    def test_archaic_word_flagged(self):
        result = stats.analyse("তাহার মনে হইল।", 125, [])
        self.assertIn("তাহার", result["written_register_tokens"])

    def test_duration_uses_positive_wpm(self):
        self.assertEqual(stats.analyse("একটি গল্প।", 100, [])["approx_duration_minutes"], 0.0)

class TopicScoringTests(unittest.TestCase):
    def candidate(self):
        return {"name": "test", "pillar": "relationships", "scores": {
            "demand": 9, "drama": 8, "emotion": 7, "curiosity": 8,
            "retention": 7, "identity": 9, "originality": 9},
            "evidence": "tentative", "archive_checked": False}

    def test_evidence_caps_apply(self):
        result = scorer.score(self.candidate())
        self.assertEqual(result["adjusted_scores"]["demand"], 6)
        self.assertEqual(result["adjusted_scores"]["originality"], 6)

    def test_invalid_evidence_rejected(self):
        c = self.candidate(); c["evidence"] = "guess"
        with self.assertRaises(ValueError): scorer.score(c)

    def test_boolean_score_rejected(self):
        c = self.candidate(); c["scores"]["drama"] = True
        with self.assertRaises(ValueError): scorer.score(c)

class ArchiveTests(unittest.TestCase):
    def test_identical_sketches_have_full_similarity(self):
        sketch = archive.sketch(["a", "b", "c", "d", "e", "f", "g", "h", "i"])
        self.assertEqual(archive.jaccard_est(sketch, sketch), 1.0)

    def test_empty_sketch_similarity_is_zero(self):
        self.assertEqual(archive.jaccard_est([], []), 0.0)

import sys
sys.path.insert(0, str(BASE))  # production modules import each other by name
common = load("common", "common.py")
voice = load("voice", "voice.py")
sound = load("sound", "sound.py")

class ProductionTests(unittest.TestCase):
    def test_split_script_on_danda_and_quotes(self):
        paras = common.split_script("আমি এলাম। সে বলল, “না।”\n\nশেষ?")
        self.assertEqual(paras, [["আমি এলাম।", "সে বলল, “না।”"], ["শেষ?"]])

    def test_respelling_changes_only_sent_text(self):
        self.assertEqual(voice.respell("রাফি এল", {"রাফি": "রা-ফি"}), "রা-ফি এল")

    def test_voice_units_number_every_sentence(self):
        units = voice.units_of([["এক।", "দুই।"], ["তিন।"]], 1700)
        self.assertEqual([n for u in units for n, _ in u], [1, 2, 3])

    def test_effect_cue_timing(self):
        sent = {1: {"start": 0.0, "end": 4.0}, 2: {"start": 4.5, "end": 9.0}}
        start, end = sound.cue_times("effects", {"at": 1, "where": "end", "seconds": 2}, sent, 9.0)
        self.assertEqual((start, end), (4.0, 6.0))

    def test_default_config_targets_long_episodes(self):
        cfg = common.read_json(common.SKILL / "assets" / "config.default.json")
        self.assertEqual(cfg["target_minutes"], [25, 35])
        self.assertTrue(cfg["per_video_credit_cap"] > 0)

if __name__ == "__main__":
    unittest.main(verbosity=2)
