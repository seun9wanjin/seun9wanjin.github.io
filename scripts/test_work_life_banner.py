"""Regression checks for the public profile, using only synthetic presets."""
from itertools import product
import json
import unittest
from xml.etree.ElementTree import fromstring

from work_life import preset_fields
from work_life_banner import TOPICS, growth_css, render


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

    def test_rounded_topic_shares_preserve_leaf_total_and_timing(self):
        self.assertEqual([name for name, _ in TOPICS], [
            "personal-sensing", "user-representation", "longitudinal-personalization",
            "ai-for-science", "web-and-tools"])
        self.assertEqual([shades[1] for _, shades in TOPICS],
                         ["#ffda64", "#59d8ff", "#65e8a9", "#c2a3ff", "#ff987c"])
        shares = (10, 10, 40, 15, 25)
        for total in (0, 1, 99, 224, 900, 5000):
            plain = fromstring(render(total, {"pose":"run"}))
            colored = fromstring(render(total, {"pose":"run"}, shares))
            def positions(root):
                return [(g.get("class"), rect.get("x"), rect.get("y"))
                        for g in root.iter() for rect in g if rect.get("class") == "leaf"]
            self.assertEqual(positions(colored), positions(plain))
            leaves = colored.findall('.//*[@class="leaf"]')
            colors = [sum(leaf.get("fill") in shades for leaf in leaves) for _, shades in TOPICS]
            self.assertEqual(sum(colors), len(leaves))
            for count, share in zip(colors, shares):
                self.assertLess(abs(count - len(leaves) * share / 100), 1)
            for name, palette in TOPICS:
                self.assertTrue(any(x.text == name and x.get("fill") == palette[1] for x in colored.iter()))

    def test_no_unrounded_or_arbitrary_topic_data(self):
        for shares in ([100, 0], [55, 5, 15, 25], [40, 30, 20, 9, 0], [50, 49, 1, 0, 0],
                       [100, -5, 0, 5, 0], [100, False, 0, 0, 0], [20, 40, 40, 'name', 0],
                       {"project": "alpha"}):
            with self.assertRaises(ValueError):
                render(8, {"pose": "walk"}, shares)
