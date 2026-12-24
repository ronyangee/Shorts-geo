"""Unit tests verifying core math, offline Korean geo lookup, subtitles, SFX, and editorial rendering."""
import json
import os
import tempfile
import unittest

import cairo
import numpy as np

from engine import audio, ease, geo, infographics, sprites, timing, transitions, typography
from engine.camera import CameraPath, View
from engine.canvas import Frame


class TestAtlasShortsEngine(unittest.TestCase):
    def test_geo_korean_lookup_and_true_size(self):
        wa = geo.admin1("Western Australia", "AUS")
        tx = geo.admin1("Texas", "USA")
        kor = geo.country("대한민국")
        self.assertGreater(len(wa.rings), 0)
        self.assertGreater(len(tx.rings), 0)
        self.assertGreater(len(kor.rings), 0)
        moved = tx.moved_to(*wa.centroid)
        self.assertEqual(len(moved), len(tx.rings))
        hits = geo.find_place("서울")
        self.assertTrue(any("서울" in h.get("ko", "") for h in hits))

    def test_camera_vanwijk_and_drift(self):
        v0 = View.at(122.0, -25.0, 42.0)
        v1 = View.at(151.2, -33.8, 16.0)
        cam = CameraPath(v0).fly(0.0, 2.0, v1).drift(2.0, 5.0, zoom=1.05)
        vmid = cam(1.0)
        self.assertGreater(vmid.w, min(v0.w, v1.w))
        self.assertAlmostEqual(cam(2.0).cx, v1.cx, places=5)
        self.assertLess(cam(5.0).w, v1.w)

    def test_word_subtitles_compact_2_to_5_words(self):
        sample = [
            {"word": "1933년,", "start": 0.0, "end": 0.6},
            {"word": "호주", "start": 0.6, "end": 0.9},
            {"word": "대륙의", "start": 0.9, "end": 1.3},
            {"word": "3분의", "start": 1.3, "end": 1.6},
            {"word": "1이", "start": 1.6, "end": 1.9},
            {"word": "독립을", "start": 1.9, "end": 2.3},
            {"word": "투표했습니다.", "start": 2.3, "end": 2.9},
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
            json.dump(sample, tf, ensure_ascii=False)
            p = tf.name
        try:
            vw = timing.Words(p, offset=0.2)
            self.assertAlmostEqual(vw.at("호주"), 0.8, places=2)
            subs = vw.build_subtitles(max_words=4, max_chars=17)
            self.assertGreaterEqual(len(subs), 2)
            for _, _, txt in subs:
                self.assertLessEqual(len(txt.split()), 5)
        finally:
            os.remove(p)

    def test_sfx_synthesis_and_canvas_sprites(self):
        track = audio.build_sfx_track(
            [(0.0, "pop", {}), (0.2, "click", {}), (0.4, "paper_flip", {}), (0.6, "vhs_ff", {}), (0.8, "thump", {})],
            duration=2.0,
        )
        self.assertEqual(track.shape[1], 2)
        self.assertGreater(float(np.abs(track).max()), 0.1)

        # Render full editorial stack onto an offscreen Cairo surface
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, 540, 960)
        ctx = cairo.Context(surf)
        ctx.scale(0.5, 0.5)
        ctx.set_source_rgb(0.08, 0.16, 0.25)
        ctx.paint()
        fr = Frame(ctx, surf, View.at(122.0, -25.0, 38.0), 1080, 1920, t=1.5, res=0.5)
        fr.grade_era(vintage=0.7)
        wa = geo.admin1("Western Australia", "AUS")
        sr = fr.spotlight(wa)
        fr.fill_flag(sr, "au-wa", wipe=0.8)
        sprites.person(ctx, 420, 900, role="voter")
        sprites.polling_place(ctx, 540, 960)
        sprites.factory(ctx, 700, 960, t=1.5)
        sprites.mine_tower(ctx, 320, 820, t=1.5)
        sprites.steamship(ctx, 260, 1020, t=1.5)
        sprites.border_barrier(ctx, 640, 880, open_p=0.2)
        sprites.money_stack(ctx, 400, 840, progress=0.9)
        sprites.hook_question(ctx, 540, 860)
        infographics.cream_card(ctx, 540, 620, "3명 중 2명", "438,000명 참여")
        infographics.ballot_ratio_diagram(ctx, 540, 760, progress=0.9)
        infographics.people_pictogram_grid(ctx, 540, 910, progress=0.9)
        infographics.editorial_stamp(ctx, 540, 620, "기각", progress=1.0)
        transitions.vhs_fast_forward(fr, progress=0.5, direction="rewind")
        typography.year_header(ctx, "1933")
        typography.voiceover_subtitle(ctx, "유권자 3명 중 2명이")
        surf.flush()
        self.assertGreater(int(np.frombuffer(surf.get_data(), dtype=np.uint8).sum()), 0)


if __name__ == "__main__":
    unittest.main()
