"""Regression checks for the public profile, using only synthetic presets."""
from itertools import product
import json
import unittest
from xml.etree.ElementTree import fromstring

from work_life import preset_fields
from work_life_banner import growth_css, render


class Banner(unittest.TestCase):
    def test_cycle(self):
        css = growth_css()
        self.assertIn(".tree {animation:grow 6s infinite ease-out}", css)
        self.assertIn("50%,100% {transform:scale(1)}", css)
        self.assertIn("50%,100% {opacity:1}", css)
        self.assertIn("prefers-reduced-motion: no-preference", css)

    def test_independent_presets(self):
        for pose, eyes, trail in product(("stand", "walk", "run"), (None, "soft", "round", "wide"),
                                         (None, "low", "mid", "high")):
            style = dict(pose=pose)
            if eyes:
                style["eyes"] = eyes
            if trail:
                style["trail"] = trail
            root = fromstring(render(100, style))
            self.assertIsNotNone(root.find(f'.//*[@class="{pose}"]'))
            shape = eyes or "round"
            self.assertIsNotNone(root.find(f'.//*[@class="eyes {shape}"]'))
            segments = root.findall('.//*[@class="activity-ring"]/*')
            self.assertEqual(len(segments), 3 if trail else 0)
            self.assertEqual(sum(p.get("stroke") != "#30445e" for p in segments),
                             [None, "low", "mid", "high"].index(trail))
            self.assertEqual(len(root.findall('.//*[@class="trail"]/*')),
                             {None: 0, "low": 1, "mid": 3, "high": 6}[trail])

    def test_reject_unexpected_inputs(self):
        for style in ({}, {"pose": "other"}, {"pose": "run", "extra": 123},
                      {"pose": "walk", "trail": 1}, {"pose": "stand", "eyes": None}):
            with self.assertRaises(ValueError):
                render(1, style)
        with self.assertRaises(ValueError):
            json.loads('{"pose":"walk","pose":"run"}', object_pairs_hook=preset_fields)
