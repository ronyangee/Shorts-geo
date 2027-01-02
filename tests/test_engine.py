"""Unit tests verifying v2 engine: Gmarket Sans Bold, brand chrome, dynamic sprites & camera,
memes bridge & Reused Content guard, 30-60s pacing, SFX, and 7-item pre-publish QA gate."""
import json
import os
import tempfile
import unittest

import cairo
import numpy as np

import make as cli
from engine import audio, brand, ease, geo, infographics, memes, render, sprites, timing, transitions, typography
from engine.camera import CameraPath, View
from engine.canvas import Frame


class TestAtlasShortsEngineV2(unittest.TestCase):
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

    def test_gmarket_sans_bold_loaded(self):
        self.assertTrue(os.path.exists(typography.FONT_GMARKET_BOLD[0]))
        font = typography.get_font("gmarket_bold", 68)
        name = " ".join(str(x) for x in font.getname())
        self.assertIn("Gmarket", name)

    def test_camera_vanwijk_whip_punch_shake_breathe(self):
        v0 = View.at(122.0, -25.0, 42.0)
        v1 = View.at(151.2, -33.8, 16.0)
        cam = (
            CameraPath(v0)
            .fly(0.0, 2.0, v1)
            .whip(2.0, 3.0, v0)
            .drift(3.0, 5.0, zoom=1.06)
            .punch(0.2, dur=0.4, zoom=1.12)
            .shake(2.2, dur=0.3, px=16.0)
            .breathe(0.01)
        )
        self.assertLess(cam(0.28).w, cam._base_view(0.28).w)  # punch zooms in
        self.assertNotAlmostEqual(cam(2.25).cx, cam._base_view(2.25).cx, places=6)  # shake offsets
        self.assertLess(cam._base_view(5.0).w, v0.w)

    def test_word_subtitles_and_kinetic_age(self):
        sample = [
            {"word": "호주", "start": 0.0, "end": 0.4},
            {"word": "땅의", "start": 0.4, "end": 0.8},
            {"word": "3분의", "start": 0.8, "end": 1.2},
            {"word": "1이", "start": 1.2, "end": 1.5},
            {"word": "독립에", "start": 1.5, "end": 2.0},
            {"word": "찬성했습니다.", "start": 2.0, "end": 2.7},
        ]
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tf:
            json.dump(sample, tf, ensure_ascii=False)
            p = tf.name
        try:
            vw = timing.Words(p, offset=0.2)
            self.assertAlmostEqual(vw.at("호주"), 0.2, places=2)
            subs = vw.build_subtitles(max_words=4, max_chars=13)
            self.assertGreaterEqual(len(subs), 2)
            txt, alpha, age = timing.active_subtitle_ex(subs, 0.35)
            self.assertTrue(len(txt) > 0)
            self.assertGreater(alpha, 0.5)
            self.assertGreater(age, 0.0)
        finally:
            os.remove(p)

    def test_meme_validation_and_sidecar_credits(self):
        # Good placement: 2.5s in 45s video (5.5% <= 20%)
        ok_warns = memes.validate_memes([dict(at=18.0, duration=2.5, src="comic:shocked")], 45.0)
        self.assertEqual(ok_warns, [])

        # Bad placement: single clip > 3.5s and ratio > 20%
        bad_warns = memes.validate_memes(
            [dict(at=5.0, duration=4.5), dict(at=15.0, duration=4.5)],
            35.0,
        )
        self.assertGreaterEqual(len(bad_warns), 2)

        # Credit sidecar harvesting
        with tempfile.TemporaryDirectory() as td:
            mdir = os.path.join(td, "assets", "memes")
            os.makedirs(mdir)
            with open(os.path.join(mdir, "sample.meme.json"), "w", encoding="utf-8") as f:
                json.dump({"title": "Shocked Cat", "credit": "Shocked Cat via Vlipsy"}, f)
            creds = memes.collect_meme_credits(td)
            self.assertIn("Shocked Cat via Vlipsy", creds)

    def test_duration_policy_and_prepublish_gate(self):
        self.assertEqual(render.MIN_DURATION_SEC, 30.0)
        self.assertEqual(render.MAX_DURATION_SEC, 60.0)
        self.assertEqual(render.MAX_SIZE_MB, 60.0)
        wa_dir = os.path.join(geo.ROOT, "projects", "wa_secession_1933")
        ok, _warns, fails = cli.run_prepublish_check(wa_dir)
        self.assertTrue(ok, f"Reference project failed QA gate: {fails}")

    def test_gemini_tts_parsing_registry_and_alignment(self):
        from engine import gemini_tts

        vid, model, style = gemini_tts.resolve_voice("korean_20s_casual")
        self.assertTrue(vid.startswith("voice_"))
        self.assertIn("gemini", model)
        self.assertTrue(len(style) > 5)

        styled = "[style: surprised]\n아니, 호주 땅이?\n[style: cheeky]\n<laugh> 진짜 불공정하죠."
        turns = gemini_tts.parse_styled_script(styled, "default")
        self.assertEqual(len(turns), 2)
        self.assertEqual(turns[0][1], "surprised")
        self.assertEqual(turns[1][1], "cheeky")
        clean = gemini_tts.strip_script_directives(styled)
        self.assertNotIn("[style:", clean)
        self.assertNotIn("<laugh>", clean)
        self.assertIn("호주", clean)

        # Sequence alignment maps noisy Whisper output back onto exact Korean tokens
        whisper_raw = [
            {"word": "호주", "start": 0.2, "end": 0.6},
            {"word": "3.600", "start": 0.7, "end": 1.4},
            {"word": "서우주", "start": 1.5, "end": 2.1},
        ]
        aligned = gemini_tts._align_whisper_to_script_tokens(whisper_raw, "호주 3.6배 서호주!", 2.5)
        self.assertEqual([w["word"] for w in aligned], ["호주", "3.6배", "서호주!"])
        self.assertLess(aligned[0]["start"], aligned[1]["start"])
        self.assertLess(aligned[1]["start"], aligned[2]["start"])

    def test_korea_cartogram_and_local_memes_active(self):
        from engine import cartogram

        shapes = geo.country_admin1_shapes("KOR", min_area=0.0001)
        self.assertEqual(len(shapes), 17)
        pop = {s.name: 1.0 for s in shapes}
        pop["Seoul"] = 9.33
        pop["Incheon"] = 3.02
        pop["Gyeonggi"] = 13.70
        cg = cartogram.build_cartogram(shapes, pop, iters=12)
        orig_cap = sum(cg.regions[k].orig_share for k in ("Seoul", "Incheon", "Gyeonggi"))
        morph_cap = sum(cg.regions[k].morphed_share for k in ("Seoul", "Incheon", "Gyeonggi"))
        self.assertLess(orig_cap, 0.20)
        self.assertGreater(morph_cap, 0.45)

        # Verify GIPHY sidecar manifests & credits are tracked (MP4 binaries stay gitignored for copyright hygiene)
        kor_dir = os.path.join(geo.ROOT, "projects", "korea_population_cartogram")
        self.assertTrue(os.path.exists(os.path.join(kor_dir, "assets", "memes", "the_wire_shocked.meme.json")))
        self.assertTrue(os.path.exists(os.path.join(kor_dir, "assets", "memes", "mind_blown_explosion.meme.json")))
        creds = memes.collect_meme_credits(kor_dir)
        self.assertTrue(any("Powered By GIPHY" in c for c in creds))

        # Verify resolve_meme_path works cleanly against project assets/memes/
        with tempfile.TemporaryDirectory() as td:
            mdir = os.path.join(td, "assets", "memes")
            os.makedirs(mdir)
            dummy = os.path.join(mdir, "clip.mp4")
            with open(dummy, "wb") as f:
                f.write(b"00")
            self.assertEqual(memes.resolve_meme_path(td, "clip.mp4"), os.path.abspath(dummy))

        # Verify GIPHY payload parser extracts ref & mp4 cleanly offline
        parsed = memes._extract_giphy_item({
            "id": "abc123",
            "title": "Test Reaction GIF",
            "url": "https://giphy.com/gifs/abc123",
            "images": {"original": {"mp4": "https://media.giphy.com/abc123.mp4", "width": "480", "height": "270"}},
        })
        self.assertEqual(parsed["ref"], "giphy:abc123")
        self.assertEqual(parsed["width"], 480)

        ok, _warns, fails = cli.run_prepublish_check(kor_dir)
        self.assertTrue(ok, f"Korea cartogram project failed QA gate: {fails}")

    def test_meme_sfx_and_nuclear_top5_project(self):
        # Verify vocal WAV stings + procedural meme SFX all render non-silent stereo audio
        meme_events = audio.collect_meme_sfx_events([
            dict(at=1.0, sfx=[("what", 0.0), ("vine_boom", 0.14)], sfx_gain=0.9),
            dict(at=2.5, sfx=[("bwek", 0.0), ("applause", 0.24)], sfx_gain=0.9),
            dict(at=4.2, sfx="airhorn"),
        ])
        self.assertEqual(len(meme_events), 5)
        extra = [
            (0.0, "nuclear_alarm", {}),
            (0.8, "dramatic_chord", {}),
            (1.8, "boing", {}),
            (2.2, "heol", {}),
            (3.0, "mworago", {}),
            (3.6, "sad_trombone", {}),
            (4.5, "clap", {}),
        ]
        track = audio.build_sfx_track(meme_events + extra, duration=6.0)
        self.assertEqual(track.shape[1], 2)
        self.assertGreater(float(np.abs(track).max()), 0.3)

        # Verify View.fit_points keeps all 7 Eurasian nuclear states inside 9:16 Safe Zone
        pts7 = [(-1.8, 53.2), (2.4, 46.6), (34.9, 31.4), (69.3, 30.2), (79.0, 21.8), (104.2, 35.8), (126.8, 39.8)]
        v7 = View.fit_points(pts7, W=1080, H=1920)
        for lo, la in pts7:
            sx, sy = v7.screen_pt(lo, la, W=1080, H=1920)
            self.assertGreaterEqual(sx, 62.0)
            self.assertLessEqual(sx, 1080.0 - 132.0)
            self.assertGreaterEqual(sy, 140.0)
            self.assertLessEqual(sy, 1920.0 - 460.0)

        # Verify Episode #3 nuclear_top5_2026 GIPHY sidecars + 8-item QA gate (incl. FRAME_CHECKS!)
        nuc_dir = os.path.join(geo.ROOT, "projects", "nuclear_top5_2026")
        self.assertTrue(os.path.exists(os.path.join(nuc_dir, "assets", "memes", "shocked_cat.meme.json")))
        self.assertTrue(os.path.exists(os.path.join(nuc_dir, "assets", "memes", "citizen_kane_applause.meme.json")))
        creds = memes.collect_meme_credits(nuc_dir)
        self.assertTrue(any("Powered By GIPHY" in c for c in creds))
        ok, _warns, fails = cli.run_prepublish_check(nuc_dir)
        self.assertTrue(ok, f"Nuclear TOP 5 project failed QA gate: {fails}")

    def test_v2_sfx_sprites_brand_and_comic_meme_render(self):
        track = audio.build_sfx_track(
            [
                (0.0, "boom", {}),
                (0.2, "pop", {}),
                (0.4, "record_scratch", {}),
                (0.6, "gavel", {}),
                (0.8, "riser", {}),
                (1.1, "ding", {}),
                (1.3, "vhs_ff", {}),
            ],
            duration=2.0,
        )
        self.assertEqual(track.shape[1], 2)
        self.assertGreater(float(np.abs(track).max()), 0.1)

        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, 540, 960)
        ctx = cairo.Context(surf)
        ctx.scale(0.5, 0.5)
        ctx.set_source_rgb(0.08, 0.16, 0.25)
        ctx.paint()
        fr = Frame(ctx, surf, View.at(122.0, -25.0, 38.0), 1080, 1920, t=1.5, res=0.5)
        fr.grade_era(vintage=0.5)
        wa = geo.admin1("Western Australia", "AUS")
        sr = fr.spotlight(wa)
        fr.fill_flag(sr, "au-wa", wipe=0.8)

        # Test all dynamic actions & props
        for idx, act in enumerate(("idle", "walk", "wave", "protest", "cheer", "shock", "angry", "talk")):
            sprites.person(ctx, 200 + idx * 80, 900, role="voter", action=act, mood="happy", t=1.5, pop_p=0.9)
        sprites.marching_crowd(fr, (115.8, -31.9), (121.4, -30.7), progress=0.6, count=3)
        sprites.polling_place(ctx, 540, 960, t=1.5, pop_p=0.95)
        sprites.factory(ctx, 700, 960, t=1.5, pop_p=0.95)
        sprites.mine_tower(ctx, 320, 820, t=1.5, pop_p=0.95)
        sprites.steamship(ctx, 260, 1020, t=1.5)
        sprites.border_barrier(ctx, 640, 880, open_p=0.2, t=1.5, alarm=True)
        sprites.money_stack(ctx, 400, 840, progress=0.9, t=1.5)
        sprites.gavel_slam(ctx, 600, 560, progress=0.7)
        sprites.radar_pulse(ctx, 500, 800, t=1.5)
        sprites.hook_question(ctx, 540, 860, symbol="?!", t=1.5)

        # Infographics + Brand UI/UX + 3D pillars + Comic meme cutaway
        pct = infographics.animated_counter(66.2, 0.8, prefix="찬성 ", suffix="%", decimals=1)
        self.assertIn("%", pct)
        infographics.cream_card(ctx, 540, 620, pct, "438,000명 참여", kicker="1933 주민투표")
        infographics.ballot_ratio_diagram(ctx, 540, 760, progress=0.9)
        infographics.people_pictogram_grid(ctx, 540, 910, progress=0.9)
        infographics.editorial_stamp(ctx, 540, 620, "전면 기각", progress=1.0)
        infographics.pillar_3d(ctx, 420, 900, height_px=220.0, label="미국", value_text="5,042발", rank_text="2위")
        infographics.ratio_clash_bars(ctx, 540, 760, "미·러", "10,462", 1.0, "7개국", "1,725", 0.165)
        brand.progress_bar(ctx, 0.45, beat_marks=[0.2, 0.5, 0.8])
        brand.chapter_pill(ctx, "01 · 테스트 챕터")
        brand.hook_banner(ctx, "호주 1/3이 독립했다?!", "종이 한 장에 무산", kicker="역사 충격 실화", t=1.5)
        brand.cta_question_card(ctx, "지금이라면 찬성 vs 반대?", t=1.5)
        memes.MemeRenderer(geo.ROOT, fps=30).draw(
            fr, [dict(at=1.0, duration=2.0, src="comic:shocked", mode="pip", top_text="잠깐", bottom_text="진짜?!")]
        )
        transitions.vhs_fast_forward(fr, progress=0.5, direction="rewind")
        typography.year_header(ctx, "1933")
        typography.voiceover_subtitle(
            ctx, "유권자 3명 중 2명이 독립에 찬성했습니다.", age=0.08, highlights={"독립": brand.GOLD_RGBA}
        )
        surf.flush()
        self.assertGreater(int(np.frombuffer(surf.get_data(), dtype=np.uint8).sum()), 0)

    def test_p0_assets_cutout_sticker_worldlayer_and_bottom_bar(self):
        import json
        import tempfile
        import cairo
        import numpy as np
        from PIL import Image, ImageDraw
        from engine import assets, geo, typography
        from engine.camera import View
        from engine.canvas import Frame

        with tempfile.TemporaryDirectory() as tmp:
            # 1) Create a synthetic white-background photo and verify remove_background + stickerize
            photo_path = os.path.join(tmp, "subject.png")
            im = Image.new("RGB", (180, 180), (255, 255, 255))
            d = ImageDraw.Draw(im)
            d.ellipse((45, 45, 135, 135), fill=(210, 48, 42))
            im.save(photo_path)

            cutout = assets.remove_background(photo_path)
            self.assertEqual(cutout.mode, "RGBA")
            arr = np.asarray(cutout)
            cy, cx = arr.shape[0] // 2, arr.shape[1] // 2
            self.assertEqual(int(arr[0, 0, 3]), 0)       # corner background removed
            self.assertGreater(int(arr[cy, cx, 3]), 200) # center subject preserved
            self.assertLess(cutout.width, 140)           # trimmed tightly around subject

            sticker = assets.stickerize(cutout, border_px=8)
            self.assertEqual(sticker.mode, "RGBA")
            self.assertGreater(sticker.width, cutout.width)

            # 2) Verify SVG loading via cairosvg + local fetch + .asset.json credit harvesting
            svg_path = os.path.join(tmp, "bolt.svg")
            with open(svg_path, "w", encoding="utf-8") as f:
                f.write(
                    '<svg xmlns="http://www.w3.org/2000/svg" width="120" height="120" viewBox="0 0 120 120">'
                    '<polygon points="65,10 25,68 58,68 48,110 95,52 62,52" fill="#FFD44C" stroke="#141821" stroke-width="5"/>'
                    '</svg>'
                )
            svg_surf = assets.load_asset_surface(svg_path, max_size=128, sticker=True)
            self.assertGreater(svg_surf.get_width(), 0)

            out_dir = os.path.join(tmp, "assets", "cutouts")
            fetched = assets.fetch_wikimedia_asset(photo_path, out_dir=out_dir, name="red_dot", cutout=True, sticker=True)
            self.assertTrue(fetched["ok"])
            self.assertTrue(os.path.exists(fetched["sidecar"]))
            with open(fetched["sidecar"], encoding="utf-8") as sf:
                self.assertIn("credit", json.load(sf))
            credits_found = assets.collect_asset_credits(tmp)
            self.assertEqual(len(credits_found), 1)

            # 3) Verify WorldLayer + fill_canvas_mask + bottom_bar subtitles + speech_callout
            surf = cairo.ImageSurface(cairo.FORMAT_RGB24, 540, 960)
            ctx = cairo.Context(surf)
            ctx.scale(0.5, 0.5)
            fr = Frame(ctx, surf, View.at(138.0, 36.0, 18.0), 1080, 1920, t=2.0, res=0.5)
            jp = geo.country("Japan")
            sr = fr.screen_rings(fr.wrap_rings(jp.merc_rings))
            fr.fill_canvas_mask(sr)

            layer = assets.WorldLayer(
                tmp,
                pins=[
                    assets.WorldPin(139.69, 35.68, src=svg_path, appear_t=0.5, base_px=120, label="도쿄 50Hz"),
                    assets.WorldPin(135.50, 34.69, src=fetched["file"], appear_t=0.8, base_px=120, label="오사카 60Hz"),
                ],
            )
            layer.draw(fr)

            typography.speech_callout(ctx, "주파수가 달라..!", 540, 640, pointer="down", t=2.0)
            typography.voiceover_subtitle(ctx, "동쪽은 50Hz, 서쪽은 60Hz", style="bottom_bar", bar_mode="hook", age=0.1)
            typography.voiceover_subtitle(ctx, "독일과 미국 발전기 때문입니다", style="bottom_bar", bar_mode="body", age=0.2)

            pts = assets.pack_points_in_polygon(jp, count=4, seed=7)
            self.assertEqual(len(pts), 4)
            surf.flush()
            self.assertGreater(int(np.frombuffer(surf.get_data(), dtype=np.uint8).sum()), 0)

    def test_p1_perspective_25d_cloud_wipe_hatch_flood_sparks_viirs_buffer(self):
        import cairo
        import numpy as np
        from engine import camera as cam_mod
        from engine import geo, tiles, transitions
        from engine.camera import View
        from engine.canvas import Frame, project_25d

        # 1) Camera pitch & bearing interpolation
        v0 = View.at(138.0, 36.0, 18.0, pitch=0.0, bearing=0.0)
        v1 = View.at(138.0, 36.0, 12.0).tilted(28.0, -12.0)
        cam = cam_mod.CameraPath(v0).fly(0.0, 2.0, v1)
        vmid = cam(1.0)
        self.assertGreater(vmid.pitch, 5.0)
        self.assertLess(vmid.bearing, -2.0)

        # 2) VIIRS tile provider URL + 12-NM maritime buffer polygon
        self.assertIn("viirs", tiles.PROVIDERS)
        ts = tiles.TileSource("viirs")
        self.assertIn("VIIRS_Black_Marble", ts.url)

        kr = geo.country("South Korea")
        buf = geo.buffer_polygon_km(kr, km=22.224)
        self.assertGreater(len(buf.merc_rings), 0)

        # 3) Canvas P1 primitives + full-bleed 0px-margin 2.5D warp + cloud_wipe
        surf = cairo.ImageSurface(cairo.FORMAT_RGB24, 540, 960)
        ctx = cairo.Context(surf)
        ctx.scale(0.5, 0.5)
        fr = Frame(ctx, surf, v1, 1080, 1920, t=1.2, res=0.5)
        fr.blueprint_backdrop(bg_hex="#1D4E89", grid_hex="#68B5F0")
        sr = fr.screen_rings(fr.wrap_rings(kr.merc_rings))
        sr_buf = fr.screen_rings(fr.wrap_rings(buf.merc_rings))
        fr.fill_hatch(sr_buf, color="#3A9BFF")
        fr.flood_reveal_mask(sr, (126.98, 37.56), progress=0.7)
        fr.boundary_sparks((126.5, 37.9), (128.4, 38.4), t=1.2)
        fr.ripple_waves(126.98, 37.56, t=1.2)

        H_mat = fr.apply_perspective_25d(pitch_deg=26.0, bearing_deg=-8.0)
        self.assertIsNotNone(H_mat)
        self.assertEqual(H_mat.shape, (3, 3))
        px, py = project_25d(540.0, 960.0, H_mat)
        self.assertTrue(np.isfinite(px) and np.isfinite(py))
        # Hard regression check: 0px black margins on all 4 corners and left/right mid-edges!
        surf.flush()
        arr_25d = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((960, 540, 4))
        for ry, rx in ((0, 0), (0, 539), (480, 0), (480, 539), (959, 0), (959, 539)):
            self.assertGreater(int(arr_25d[ry, rx, :3].sum()), 40, f"Black border pixel detected at ({rx},{ry})!")

        for r_name in ("graduate", "cosplay", "professor"):
            sprites.person(ctx, 300, 900, role=r_name, action="cheer", mood="happy", t=1.2)

        transitions.cloud_wipe(fr, progress=0.5)
        surf.flush()
        self.assertGreater(int(np.frombuffer(surf.get_data(), dtype=np.uint8).sum()), 0)

    def test_p2_timeline_export_schema(self):
        import json
        import tempfile
        from engine.timeline_export import export_project_timeline

        project_dir = os.path.join(geo.ROOT, "projects", "nuclear_top5_2026")
        with tempfile.TemporaryDirectory() as tmp:
            out_json = os.path.join(tmp, "timeline.json")
            data = export_project_timeline(project_dir, out_json, sample_hz=5.0)
            self.assertEqual(data["schema"], "atlas-shorts/timeline/v1")
            self.assertEqual(data["width"], 1080)
            self.assertEqual(data["height"], 1920)
            self.assertEqual(data["fps"], 30)
            self.assertGreater(len(data["camera_samples"]), 50)
            self.assertIn("pitch", data["camera_samples"][0])
            self.assertIn("bearing", data["camera_samples"][0])
            self.assertGreater(len(data["subtitles"]), 5)
            self.assertTrue(os.path.exists(out_json))
            with open(out_json, encoding="utf-8") as f:
                reloaded = json.load(f)
            self.assertEqual(reloaded["schema"], "atlas-shorts/timeline/v1")

    def test_v3_articulated_characters_roles_actions_moods_props(self):
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 540, 960)
        ctx = cairo.Context(surf)
        ctx.scale(0.5, 0.5)
        self.assertGreaterEqual(len(sprites.CHARACTER_ROLES), 15)
        self.assertGreaterEqual(len(sprites.CHARACTER_ACTIONS), 18)
        self.assertGreaterEqual(len(sprites.CHARACTER_MOODS), 10)
        self.assertGreaterEqual(len(sprites.CHARACTER_PROPS), 14)
        for i, role in enumerate(sprites.CHARACTER_ROLES):
            act = sprites.CHARACTER_ACTIONS[i % len(sprites.CHARACTER_ACTIONS)]
            mood = sprites.CHARACTER_MOODS[i % len(sprites.CHARACTER_MOODS)]
            prop = sprites.CHARACTER_PROPS[i % len(sprites.CHARACTER_PROPS)]
            sprites.person(ctx, 180 + (i % 5) * 180, 400 + (i // 5) * 240, scale=1.1, role=role, action=act, mood=mood, prop=prop, t=0.8)
        surf.flush()
        self.assertGreater(int(np.frombuffer(surf.get_data(), dtype=np.uint8).sum()), 0)

    def test_auto_fit_cards_and_full_edge_reference_lines(self):
        # 1) fit_font_size must strictly keep long Korean copy inside max_width
        txt = "겨우 3.8km 떨어졌는데 날짜가 하루 다름"
        fitted = typography.fit_font_size(txt, "gmarket_medium", max_width=460.0, start_size=31, min_size=16)
        self.assertLessEqual(typography.measure_text_width(txt, "gmarket_medium", fitted), 460.0)

        opt = "당장 타임머신 도전"
        opt_sz = typography.fit_font_size(opt, "gmarket_bold", max_width=252.0, start_size=32, min_size=16)
        self.assertLessEqual(typography.measure_text_width(opt, "gmarket_bold", opt_sz), 252.0)

        # 2) Full-edge meridian_line & parallel_line must draw all the way to bottom/right canvas edges!
        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 540, 960)
        ctx = cairo.Context(surf)
        ctx.scale(0.5, 0.5)
        fr = Frame(ctx, surf, View.at(-168.99, 65.77, 11.5).tilted(17.5, 0.0), 1080, 1920, t=1.0, res=0.5)
        fr.meridian_line(-168.99, dash=[18, 12], progress=1.0)
        fr.parallel_line(65.77, dash=[16, 10], progress=1.0)
        fr.apply_perspective_25d()
        infographics.cream_card(
            ctx, 540, 720, "시차 무려 21시간!", "겨우 3.8km 떨어졌는데 날짜가 하루 다름",
            kicker="지구에서 가장 극단적인 시차", width=650, height=150, show_checkbox=True,
        )
        brand.cta_question_card(
            ctx, "겨울에 빙판길 건너보고 싶나요?", option_a="당장 타임머신 도전", option_b="무서워서 패스",
            kicker="댓글로 선택!", W=1080, y=1060.0,
        )
        surf.flush()
        arr = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((960, 540, 4))
        # Bottom edge row (y=950..959) around center meridian must have non-zero drawn pixels!
        self.assertGreater(int(arr[950:960, 220:320, :3].sum()), 0)

    def test_tectonic_foley_sfx_earth_rip_and_slam(self):
        self.assertIn("earth_rip", audio.SFX_GEN)
        self.assertIn("earth_slam", audio.SFX_GEN)
        rip = audio.earth_rip(dur=1.45, gain=0.88)
        slam = audio.earth_slam(dur=0.85, gain=0.88)
        self.assertEqual(rip.ndim, 2)
        self.assertEqual(rip.shape[1], 2)
        self.assertEqual(slam.ndim, 2)
        self.assertEqual(slam.shape[1], 2)
        self.assertGreater(float(np.abs(rip).max()), 0.35)
        self.assertGreater(float(np.abs(slam).max()), 0.35)
        self.assertLessEqual(float(np.abs(rip).max()), 1.0)
        self.assertLessEqual(float(np.abs(slam).max()), 1.0)
        track = audio.build_sfx_track(
            [(0.1, "earth_rip", {"dur": 1.2}), (1.5, "earth_slam", {"dur": 0.7})],
            duration=2.5,
        )
        self.assertEqual(track.shape[1], 2)
        self.assertGreater(float(np.abs(track).max()), 0.3)

    def test_font_validation_safe_zone_ssot_and_auto_subtitles(self):
        from types import SimpleNamespace
        from engine import render as ren

        # 1) Safe Zone SSOT constants
        self.assertEqual((brand.SAFE_LEFT, brand.SAFE_RIGHT, brand.SAFE_TOP, brand.SAFE_BOTTOM), (62, 920, 275, 1460))

        # 2) Font alias & strict unknown-family ValueError
        f_med = typography.get_font("gmarket_med", 28)
        self.assertIsNotNone(f_med)
        with self.assertRaises(ValueError):
            typography.get_font("nonexistent_font_xyz", 28)

        # 3) Engine-level automatic kinetic subtitle compositing + duplicate prevention
        dummy_tiles = SimpleNamespace(draw=lambda ctx, v, W, H: None)
        base_scene = SimpleNamespace(
            W=1080, H=1920, FPS=30, DURATION=5.0,
            ATTRIBUTION=False,
            SUBTITLES=[(0.0, 3.0, "자동 자막 테스트")],
            HIGHLIGHTS={"자막": brand.GOLD_RGBA},
            basemap_visible=lambda _t: False,
            camera=lambda _t: View.at(127.8, 36.2, 12.0),
            draw=lambda fr, st: None,
        )
        surf_auto = ren.render_frame(base_scene, {}, dummy_tiles, t=1.0, res=0.25)
        self.assertGreater(int(np.frombuffer(surf_auto.get_data(), dtype=np.uint8).sum()), 0)

        # When scene manually draws subtitles, was_subtitle_drawn(ctx) flips True and auto-draw skips cleanly
        drawn_flag = []

        def _manual_draw(fr, st):
            typography.voiceover_subtitle(fr.ctx, "수동 자막", alpha=1.0, age=0.1, W=fr.W)
            drawn_flag.append(typography.was_subtitle_drawn(fr.ctx))

        manual_scene = SimpleNamespace(**{**base_scene.__dict__, "draw": _manual_draw})
        ren.render_frame(manual_scene, {}, dummy_tiles, t=1.0, res=0.5)
        self.assertEqual(drawn_flag, [True])

    def test_buildings_depth_parallax_construction_morph_and_geo_anchor(self):
        import tempfile
        from PIL import Image, ImageDraw
        from engine import buildings

        with tempfile.TemporaryDirectory() as tmp:
            bpath = os.path.join(tmp, "tower.png")
            im = Image.new("RGBA", (140, 260), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            d.rectangle((35, 30, 105, 250), fill=(190, 200, 215, 255))
            d.polygon([(70, 8), (50, 35), (90, 35)], fill=(220, 225, 232, 255))
            im.save(bpath)

            rgba = buildings.load_building_rgba(bpath)
            depth = buildings.compute_depth_map(bpath)
            self.assertEqual(depth.shape, rgba.shape[:2])
            self.assertLess(float(depth[-2:, :].mean()), 0.15)      # base pinned to map plane
            self.assertGreater(float(depth[:40, :].max()), 0.50)    # upper tower protruding

            warped = buildings.warp_depth_parallax(rgba, depth, shift_x=6.0, shift_y=-2.0)
            self.assertEqual(warped.shape, rgba.shape)
            hazed = buildings.apply_ground_haze(warped)
            self.assertEqual(hazed.shape, rgba.shape)

            surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 540, 960)
            ctx = cairo.Context(surf)
            ctx.scale(0.5, 0.5)
            v = View.at(139.72, 35.68, 2.5).tilted(22.0, -8.0)
            fr = Frame(ctx, surf, v, 1080, 1920, t=1.5, res=0.5)
            H_mat = fr.apply_perspective_25d()

            specs = [
                buildings.BuildingSpec(
                    src=bpath, lon=139.71 + i * 0.04, lat=35.67,
                    t_start=0.2 + i * 0.2, rise_dur=0.6, height_px=220.0,
                    style=st_name, title=f"타워 {i+1}", subtitle="건축가 테스트",
                )
                for i, st_name in enumerate(buildings.RISE_STYLES)
            ]
            boxes = buildings.draw_building_group(fr, specs, H_mat=H_mat, auto_dim_prev_plaque=True)
            self.assertEqual(len(boxes), len(buildings.RISE_STYLES))
            surf.flush()
            self.assertGreater(int(np.frombuffer(surf.get_data(), dtype=np.uint8).sum()), 0)

    def test_globe3d_orthographic_renderer(self):
        from engine import globe3d

        px, py, vis = globe3d.project_ortho(137.0, 36.0, 137.0, 36.0, 540.0, 900.0, 360.0)
        self.assertTrue(vis)
        self.assertAlmostEqual(px, 540.0, places=1)
        self.assertAlmostEqual(py, 900.0, places=1)

        rgba = globe3d.render_globe_rgba(137.0, 36.0, radius_px=96, allow_network=False)
        self.assertEqual(rgba.shape[2], 4)
        self.assertGreater(int(rgba[:, :, 3].max()), 200)

        surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, 540, 960)
        ctx = cairo.Context(surf)
        ctx.scale(0.5, 0.5)
        fr = Frame(ctx, surf, View.at(137.0, 36.0, 20.0), 1080, 1920, t=0.6, res=0.5)
        globe3d.draw_globe_3d(fr, 137.0, 36.0, radius_px=320.0, allow_network=False, target_ll=(139.7, 35.7))
        surf.flush()
        self.assertGreater(int(np.frombuffer(surf.get_data(), dtype=np.uint8).sum()), 0)

    def test_storyboard_yaml_ab_variants_and_beat_grid(self):
        import tempfile
        from types import SimpleNamespace
        from engine import render as ren
        from engine.timing import BeatGrid, snap_to_beat

        grid = BeatGrid(bpm=108.0)
        snapped = grid.snap(0.54, max_shift=0.14)
        self.assertAlmostEqual(snapped, 60.0 / 108.0, places=2)
        self.assertAlmostEqual(snap_to_beat(1.10, bpm=108.0), 120.0 / 108.0, places=2)

        with tempfile.TemporaryDirectory() as tmp:
            sb_path = os.path.join(tmp, "storyboard.yaml")
            with open(sb_path, "w", encoding="utf-8") as f:
                f.write(
                    "width: 1080\nheight: 1920\nfps: 30\nduration: 32.0\n"
                    "beat_sync: true\nbpm: 108.0\n"
                    "hook_variants:\n"
                    "  A:\n    kicker: 'A안'\n    lines: ['한국 0명 vs 일본 9명', '건축 도시 TOP 4']\n"
                    "  B:\n    kicker: 'B안'\n    lines: ['도쿄에만 80채?!', '일본 거장 지도']\n"
                    "globe_intro: { lon: 137.0, lat: 36.0, end: 1.8, allow_network: false }\n"
                    "subtitles:\n  - [0.2, 2.5, '한국 0명 vs 일본 9명']\n"
                )
            mod_a = ren.load_scene(sb_path, variant="A")
            mod_b = ren.load_scene(sb_path, variant="B")
            self.assertEqual(mod_a.HOOK_LINES[0], "한국 0명 vs 일본 9명")
            self.assertEqual(mod_b.HOOK_LINES[0], "도쿄에만 80채?!")
            st = mod_a.setup()
            dummy_tiles = SimpleNamespace(draw=lambda ctx, v, W, H: None)
            surf = ren.render_frame(mod_a, st, dummy_tiles, t=0.6, res=0.25)
            self.assertGreater(int(np.frombuffer(surf.get_data(), dtype=np.uint8).sum()), 0)

    def test_sidechain_ducking_filtergraph_and_channel_metrics(self):
        import tempfile
        from tools import channel_metrics as cm

        # 1) BGM catalog metadata + FFmpeg sidechaincompress graph
        meta = audio.resolve_music_meta(("signature", -12.5))
        self.assertIsNotNone(meta)
        self.assertIn("Atlas Curiosity", meta["title"])
        _, default_gain = audio.resolve_music_track("signature")
        self.assertEqual(default_gain, -12.5)
        filt = audio.build_mix_filtergraph(
            dur=38.0, sfx_db=-6.0, vo_entries=[(2, 200)], meme_entries=[],
            bgm_idx=3, bgm_db=-12.5, duck_bgm=True,
        )
        joined = ";".join(filt)
        self.assertIn("sidechaincompress", joined)
        self.assertIn("[m_raw][vo_sc]", joined)

        # 2) Channel VPH & hook-weight metrics
        data = cm.load_metrics()
        self.assertGreaterEqual(data["summary"]["tracked_videos"], 25)
        self.assertGreater(data["hook_weights"]["comparison_scale"], data["hook_weights"]["overcrowded_top10_list"])
        rec = cm.recommend_hooks(data)
        self.assertGreaterEqual(len(rec["prioritize"]), 2)
        self.assertGreaterEqual(len(rec["avoid"]), 1)

        with tempfile.TemporaryDirectory() as tmp:
            p = os.path.join(tmp, "metrics.json")
            updated = cm.update_video_metric("vid_test", "테스트 영상", 2400, 12.0, "comparison_scale", path=p)
            self.assertAlmostEqual(updated["videos"][0]["vph"], 200.0, places=1)


    def test_fill_flag_world_locked_across_camera_moves(self):
        """Flag texture must stay pinned to geographic coordinates across pan/zoom moves."""
        jp = geo.country("Japan")
        kr = geo.country("South Korea")

        def _flag_uv(fr: Frame, sr, lon: float, lat: float) -> tuple[float, float]:
            bx0, by0, bx1, by1 = sr.flag_bbox_main
            px, py = fr.ll_to_screen(lon, lat)
            return (px - bx0) / (bx1 - bx0), (py - by0) / (by1 - by0)

        surf_a = cairo.ImageSurface(cairo.FORMAT_RGB24, 1080, 1920)
        surf_b = cairo.ImageSurface(cairo.FORMAT_RGB24, 1080, 1920)
        # View A: wide overview (all Japanese islands visible)
        fr_wide = Frame(cairo.Context(surf_a), surf_a, View.at(135.0, 36.0, 22.0), 1080, 1920, t=0.0)
        # View B: zoomed tightly onto Kyoto/Osaka (Hokkaido & Kyushu culled offscreen!)
        fr_zoom = Frame(cairo.Context(surf_b), surf_b, View.at(135.76, 35.01, 4.5), 1080, 1920, t=1.0)

        sr_jp_wide = fr_wide.screen_rings(fr_wide.wrap_rings(jp.merc_rings))
        sr_jp_zoom = fr_zoom.screen_rings(fr_zoom.wrap_rings(jp.merc_rings))
        self.assertGreater(len(sr_jp_wide), len(sr_jp_zoom))  # confirms outer islands were culled

        u_w, v_w = _flag_uv(fr_wide, sr_jp_wide, 135.76, 35.01)
        u_z, v_z = _flag_uv(fr_zoom, sr_jp_zoom, 135.76, 35.01)
        self.assertAlmostEqual(u_w, u_z, places=6)
        self.assertAlmostEqual(v_w, v_z, places=6)

        # Also check rendered pixel color at Kyoto stays identical (zero texture sliding!)
        fr_wide.fill_flag(sr_jp_wide, "jp", alpha=1.0, preserve_relief=0.0)
        fr_zoom.fill_flag(sr_jp_zoom, "jp", alpha=1.0, preserve_relief=0.0)
        surf_a.flush()
        surf_b.flush()
        buf_a = np.frombuffer(surf_a.get_data(), dtype=np.uint8).reshape((1920, 1080, 4))
        buf_b = np.frombuffer(surf_b.get_data(), dtype=np.uint8).reshape((1920, 1080, 4))
        kx_a, ky_a = fr_wide.ll_to_screen(135.76, 35.01)
        kx_b, ky_b = fr_zoom.ll_to_screen(135.76, 35.01)
        px_a = buf_a[int(round(ky_a)), int(round(kx_a)), :3].astype(int)
        px_b = buf_b[int(round(ky_b)), int(round(kx_b)), :3].astype(int)
        self.assertLessEqual(int(np.abs(px_a - px_b).max()), 4)

        # Same check for South Korea (wide vs tight Seoul zoom where Jeju is offscreen)
        fr_kr_z = Frame(cairo.Context(surf_b), surf_b, View.at(126.98, 37.56, 3.2), 1080, 1920, t=2.0)
        sr_kr_w = fr_wide.screen_rings(fr_wide.wrap_rings(kr.merc_rings))
        sr_kr_z = fr_kr_z.screen_rings(fr_kr_z.wrap_rings(kr.merc_rings))
        uk_w, vk_w = _flag_uv(fr_wide, sr_kr_w, 126.98, 37.56)
        uk_z, vk_z = _flag_uv(fr_kr_z, sr_kr_z, 126.98, 37.56)
        self.assertAlmostEqual(uk_w, uk_z, places=6)
        self.assertAlmostEqual(vk_w, vk_z, places=6)


    def test_youtube_upload_payload_and_resumable_flow(self):
        import io
        import json
        import tempfile
        import urllib.error
        from unittest import mock
        from tools import youtube_upload as yu

        meta = {
            "title": "한일 도시 경제력 비교",
            "description": "공식 통계 비교입니다.",
            "hashtags": ["#한일비교", "#쇼츠"],
            "tags": ["#한일비교", "서울", "서울"],
            "categoryId": "27",
            "defaultLanguage": "ko",
            "madeForKids": False,
            "containsSyntheticMedia": False,
            "privacyStatus": "unlisted",
        }
        body = yu.build_video_body(meta, privacy="public")
        self.assertEqual(body["status"]["privacyStatus"], "public")
        self.assertFalse(body["status"]["selfDeclaredMadeForKids"])
        self.assertFalse(body["status"]["containsSyntheticMedia"])
        self.assertIn("#한일비교 #쇼츠", body["snippet"]["description"])
        self.assertEqual(body["snippet"]["tags"], ["한일비교", "서울"])

        sched = yu.build_video_body(meta, privacy="public", publish_at="2026-12-31T18:00:00+09:00")
        self.assertEqual(sched["status"]["privacyStatus"], "private")
        self.assertEqual(sched["status"]["publishAt"], "2026-12-31T18:00:00+09:00")

        class _Resp:
            def __init__(self, status: int, data: bytes, headers: dict | None = None):
                self.status = status
                self._data = data
                self.headers = headers or {}

            def read(self) -> bytes:
                return self._data

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        # Mock token refresh
        with mock.patch(
            "urllib.request.urlopen",
            return_value=_Resp(200, json.dumps({"access_token": "tok_abc", "expires_in": 3600}).encode("utf-8")),
        ):
            tok = yu.refresh_access_token("cid", "csec", "rtok")
            self.assertEqual(tok["access_token"], "tok_abc")

        # Mock 2-chunk resumable upload: init POST -> 308 chunk 1 -> 200 chunk 2
        with tempfile.TemporaryDirectory() as tmp:
            mp4 = os.path.join(tmp, "demo.mp4")
            chunk_sz = 256 * 1024
            with open(mp4, "wb") as f:
                f.write(b"\x00" * (chunk_sz + 1234))

            calls = []

            def _fake_urlopen(req, timeout=120.0):
                calls.append((req.get_method(), req.full_url, req.get_header("Content-range")))
                if len(calls) == 1:
                    return _Resp(200, b"", {"Location": "https://upload.example/session/1"})
                if len(calls) == 2:
                    raise urllib.error.HTTPError(
                        req.full_url, 308, "Resume Incomplete",
                        {"Range": f"bytes=0-{chunk_sz - 1}"}, io.BytesIO(b""),
                    )
                return _Resp(
                    200,
                    json.dumps({"id": "abc123XYZ", "status": {"privacyStatus": "unlisted"}}).encode("utf-8"),
                )

            with mock.patch("urllib.request.urlopen", side_effect=_fake_urlopen):
                out = yu.upload_video(mp4, body, "tok_abc", chunk_size=chunk_sz)
            self.assertEqual(out["id"], "abc123XYZ")
            self.assertEqual(len(calls), 3)
            self.assertEqual(calls[0][0], "POST")
            self.assertEqual(calls[1][0], "PUT")
            self.assertEqual(calls[2][0], "PUT")

    def test_ci_publish_short_helpers(self):
        import json
        import tempfile
        from datetime import datetime, timezone
        from tools import ci_publish_short as ci

        # >=15 min before target KST -> scheduled_public with --publish-at
        now_early = datetime(2027, 1, 2, 22, 30, 0, tzinfo=timezone.utc)  # 2027-01-03 07:30 KST
        args, priv, kst_s, utc_s = ci.resolve_publish_args("2027-01-03T08:30:00+09:00", now_utc=now_early)
        self.assertEqual(args, ["--publish-at", "2027-01-03T08:30:00+09:00"])
        self.assertEqual(priv, "scheduled_public")
        self.assertEqual(utc_s, "2027-01-02T23:30:00Z")

        # <15 min before target KST -> immediate --privacy public
        now_late = datetime(2027, 1, 2, 23, 20, 0, tzinfo=timezone.utc)  # 2027-01-03 08:20 KST
        args2, priv2, _, _ = ci.resolve_publish_args("2027-01-03T08:30:00+09:00", now_utc=now_late)
        self.assertEqual(args2, ["--privacy", "public"])
        self.assertEqual(priv2, "public")

        # Upload JSON stdout parser + idempotency
        parsed = ci.parse_upload_json('[upload] -> https://youtube.com/shorts/XYZ\n{"ok": true, "video_id": "XYZ", "url": "https://youtube.com/shorts/XYZ", "title": "T"}\n')
        self.assertEqual(parsed["video_id"], "XYZ")
        self.assertTrue(ci.is_already_published({"history": [{"slug": "demo_ep"}]}, "demo_ep"))
        self.assertFalse(ci.is_already_published({"history": [{"slug": "demo_ep"}]}, "other_ep"))

        # Word fixes helper
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "vo"), exist_ok=True)
            wp = os.path.join(tmp, "vo", "words.json")
            with open(wp, "w", encoding="utf-8") as f:
                json.dump([{"word": "오타", "start": 0.0, "end": 0.5}], f, ensure_ascii=False)
            ci.apply_word_fixes(tmp, {"오타": "교정"})
            with open(wp, encoding="utf-8") as f:
                fixed = json.load(f)
            self.assertEqual(fixed[0]["word"], "교정")

    def test_thumbnail_generator_and_youtube_thumbnail_upload(self):
        import json
        import tempfile
        from types import SimpleNamespace
        from unittest import mock
        from PIL import Image
        from engine import thumbnail as th
        from tools import youtube_upload as yu

        # 1) engine/thumbnail.py renders clean subtitle-free 1080x1920 JPEG
        dummy_scene = SimpleNamespace(
            W=1080, H=1920, FPS=30, DURATION=30.0,
            THUMBNAIL_T=1.0,
            ATTRIBUTION=False,
            SUBTITLES=[(0.0, 5.0, "썸네일에서는 숨겨져야 하는 자막")],
            HOOK_KICKER="테스트 키커",
            HOOK_LINES=("한국 1년 GDP", "미국 딱 1개 주?"),
            basemap_visible=lambda _t: False,
            camera=lambda _t: View.at(127.8, 36.2, 12.0),
            draw=lambda fr, st: fr.ctx.set_source_rgb(0.12, 0.25, 0.45) or fr.ctx.paint(),
        )
        dummy_tiles = SimpleNamespace(
            tiles_for=lambda v, W, H: [],
            prefetch=lambda need: None,
            draw=lambda ctx, v, W, H: None,
        )
        with tempfile.TemporaryDirectory() as tmp:
            scene_stub = os.path.join(tmp, "scene.py")
            with open(scene_stub, "w", encoding="utf-8") as f:
                f.write("# stub\n")
            out_jpg = os.path.join(tmp, "thumbnail.jpg")
            with mock.patch("engine.render.load_scene", return_value=dummy_scene), \
                 mock.patch("engine.tiles.TileSource", return_value=dummy_tiles):
                result = th.render_thumbnail(scene_stub, out_path=out_jpg, overlay_hook=True)
            self.assertEqual(result, out_jpg)
            self.assertTrue(os.path.exists(out_jpg))
            self.assertGreater(os.path.getsize(out_jpg), 5000)
            with Image.open(out_jpg) as im:
                self.assertEqual(im.size, (1080, 1920))
                self.assertEqual(im.format, "JPEG")
            # Ensure MANUAL_SUBTITLES restored after rendering
            self.assertFalse(getattr(dummy_scene, "MANUAL_SUBTITLES", False))

            # 2) tools/youtube_upload.py wait_until_processed + upload_thumbnail
            class _Resp:
                def __init__(self, data: bytes):
                    self._data = data

                def read(self) -> bytes:
                    return self._data

                def __enter__(self):
                    return self

                def __exit__(self, *args):
                    return False

            poll_calls = []

            def _fake_poll(req, timeout=20.0):
                poll_calls.append(req.full_url)
                status = "uploaded" if len(poll_calls) == 1 else "processed"
                return _Resp(json.dumps({"items": [{"status": {"uploadStatus": status}}]}).encode("utf-8"))

            with mock.patch("urllib.request.urlopen", side_effect=_fake_poll), \
                 mock.patch("time.sleep", return_value=None):
                final_status = yu.wait_until_processed("vid123", "tok_abc", timeout_s=30.0, poll_interval_s=0.01)
            self.assertEqual(final_status, "processed")
            self.assertEqual(len(poll_calls), 2)

            thumb_reqs = []

            def _fake_thumb(req, timeout=60.0):
                thumb_reqs.append((req.get_method(), req.full_url, req.get_header("Content-type")))
                return _Resp(json.dumps({"items": [{"default": {"url": "https://i.ytimg.com/vi/vid123/default.jpg"}}]}).encode("utf-8"))

            with mock.patch("urllib.request.urlopen", side_effect=_fake_thumb):
                tres = yu.upload_thumbnail("vid123", out_jpg, "tok_abc")
            self.assertIn("items", tres)
            self.assertEqual(thumb_reqs[0][0], "POST")
            self.assertIn("thumbnails/set?uploadType=media&videoId=vid123", thumb_reqs[0][1])
            self.assertEqual(thumb_reqs[0][2], "image/jpeg")

    def test_code_review_critical_high_medium_fixes(self):
        import tempfile
        from types import SimpleNamespace
        from unittest import mock
        from engine import buildings, surfaces, tiles

        # 1) Storyboard spotlights + punch duration fix (no TypeError on spotlights, punch expires cleanly)
        with tempfile.TemporaryDirectory() as tmp:
            sb_path = os.path.join(tmp, "storyboard.yaml")
            with open(sb_path, "w", encoding="utf-8") as f:
                f.write(
                    "width: 1080\nheight: 1920\nfps: 30\nduration: 32.0\nbeat_sync: false\n"
                    "spotlights:\n  - { iso: 'KOR', t0: 0.0, t1: 5.0, glow: '#FFE052', dim: 0.40 }\n"
                    "camera:\n  start: { lon: 127.8, lat: 36.2, span: 12.0 }\n"
                    "  moves:\n    - { type: 'punch', t0: 15.0, t1: 15.4, zoom: 1.15 }\n"
                    "  breathe: 0.0\n"
                )
            mod = render.load_scene(sb_path)
            st = mod.setup()
            dummy_tiles = SimpleNamespace(draw=lambda ctx, v, W, H: None)
            surf = render.render_frame(mod, st, dummy_tiles, t=1.0, res=0.25)
            self.assertGreater(int(np.frombuffer(surf.get_data(), dtype=np.uint8).sum()), 0)
            # Punch active at 15.1s, strictly finished by 20.0s!
            self.assertLess(mod.camera(15.1).w, mod.camera(20.0).w)
            self.assertAlmostEqual(mod.camera(20.0).w, mod.camera(10.0).w, places=6)

        # 2) Antimeridian (±180°) shortest-path flight & bearing wrap
        tokyo = View.at(139.7, 35.7, 25.0, bearing=170.0)
        alaska = View.at(-150.0, 61.2, 25.0, bearing=-170.0)
        pac_cam = CameraPath(tokyo).fly(0.0, 2.0, alaska)
        mid = pac_cam(1.0)
        mid_lon, _ = mid.lonlat()
        # Midpoint between 139.7E and 150W across Pacific is ~175W (|lon| > 140), NOT ~5W near Europe!
        self.assertGreater(abs(mid_lon), 140.0)
        self.assertGreater(abs(((mid.bearing + 180.0) % 360.0) - 180.0), 165.0)

        # 3) TileSource max_level=None guard + .png extension for viirs + USED_PROVIDERS reset
        ts_viirs = tiles.TileSource("viirs", max_level=None)
        self.assertEqual(ts_viirs.max_level, 8)
        self.assertTrue(ts_viirs.path(2, 1, 1).endswith(".png"))

        # 4) Premultiplied BGRA conversion & MemeRenderer blur_bg cache key isolation
        raw_bgra = np.zeros((4, 4, 4), dtype=np.uint8)
        raw_bgra[:, :, 0] = 200  # B
        raw_bgra[:, :, 3] = 128  # 50% alpha
        cs = surfaces.bgra_bytes_to_cairo_surface(raw_bgra, 4, 4, premultiply=True)
        cs_arr = np.frombuffer(cs.get_data(), dtype=np.uint8).reshape((4, cs.get_stride() // 4, 4))[:, :4, :]
        self.assertTrue(98 <= int(cs_arr[0, 0, 0]) <= 102)
        self.assertEqual(int(cs_arr[0, 0, 3]), 128)

        mr = memes.MemeRenderer("/tmp", fps=10)
        fake_raw = bytes(16 * 16 * 4 * 2)
        with mock.patch("subprocess.check_output", return_value=fake_raw) as m_ff:
            mr._load_clip("/tmp/fake.mp4", 16, 16, 0.2, blur_bg=False)
            mr._load_clip("/tmp/fake.mp4", 16, 16, 0.2, blur_bg=True)
            self.assertEqual(m_ff.call_count, 2)  # distinct cache entries for pip vs blurred cut

        # 5) Building parallax LRU surface cache hit
        buildings._cached_building_surface.cache_clear()
        with tempfile.TemporaryDirectory() as tmp:
            from PIL import Image

            bp = os.path.join(tmp, "b.png")
            Image.new("RGBA", (40, 80), (180, 190, 205, 255)).save(bp)
            s1 = buildings._cached_building_surface(bp, 1.25, -0.5, True)
            s2 = buildings._cached_building_surface(bp, 1.25, -0.5, True)
            self.assertIs(s1, s2)
            self.assertGreaterEqual(buildings._cached_building_surface.cache_info().hits, 1)

        # 6) Binary-search fit_font_size exact boundary match
        txt = "대한민국 수도권 인구 집중 충격 비교 테스트"
        fitted = typography.fit_font_size(txt, "gmarket_bold", max_width=520.0, start_size=72, min_size=16)
        self.assertLessEqual(typography.measure_text_width(txt, "gmarket_bold", fitted), 520.0)
        if fitted < 72:
            self.assertGreater(typography.measure_text_width(txt, "gmarket_bold", fitted + 1), 520.0)

        # 7) 2-pass linear loudnorm JSON parser & filtergraph builder
        sample_stderr = (
            "[Parsed_loudnorm_4 @ 0x55] \n{\n"
            '  "input_i" : "-18.42",\n  "input_tp" : "-2.15",\n'
            '  "input_lra" : "7.30",\n  "input_thresh" : "-28.60",\n'
            '  "target_offset" : "0.45"\n}\n'
        )
        stats = audio.parse_loudnorm_json(sample_stderr)
        self.assertIsNotNone(stats)
        fg_lin = ";".join(
            audio.build_mix_filtergraph(35.0, -6.0, [(2, 100)], [], 3, -12.5, duck_bgm=True, loudnorm_stats=stats)
        )
        self.assertIn("linear=true", fg_lin)
        self.assertIn("measured_I=-18.42", fg_lin)

    def test_competitor_benchmark_helpers_and_gemini_fallback(self):
        import io
        import json
        import urllib.error
        from unittest import mock
        from tools import competitor_benchmark as cb

        # 1) URL normalization across Shorts, watch, youtu.be, and bare ID
        for ref in (
            "https://www.youtube.com/shorts/UKhyH6_XGxI",
            "https://www.youtube.com/watch?v=UKhyH6_XGxI&t=5s",
            "https://youtu.be/UKhyH6_XGxI",
            "UKhyH6_XGxI",
        ):
            vid, can_url = cb.normalize_youtube_url(ref)
            self.assertEqual(vid, "UKhyH6_XGxI")
            self.assertEqual(can_url, "https://www.youtube.com/watch?v=UKhyH6_XGxI")
        with self.assertRaises(ValueError):
            cb.normalize_youtube_url("https://example.com/not-youtube")

        # 2) ISO-8601 duration parsing & tilde sanitization
        self.assertEqual(cb.parse_iso8601_duration("PT1M43S"), 103)
        self.assertEqual(cb.parse_iso8601_duration("PT58S"), 58)
        self.assertEqual(cb.parse_iso8601_duration("PT1H2M3S"), 3723)
        self.assertNotIn("~", cb.sanitize_md("0~3초 훅"))

        # 3) Gemini multimodal request payload + HTTP 503 fallback + secret redaction
        class _Resp:
            def __init__(self, payload: dict):
                self._b = json.dumps(payload).encode("utf-8")

            def read(self) -> bytes:
                return self._b

            def __enter__(self):
                return self

            def __exit__(self, *args):
                return False

        sent = []

        def _fake_gemini(req, timeout=120.0):
            sent.append((req.full_url, json.loads(req.data.decode("utf-8"))))
            if len(sent) == 1:
                raise urllib.error.HTTPError(
                    req.full_url, 503, "Unavailable", {}, io.BytesIO(b"secret_test_key overloaded"),
                )
            return _Resp(
                {
                    "candidates": [{"content": {"parts": [{"text": "0~3초 훅 분석 결과"}]}}],
                    "usageMetadata": {"totalTokenCount": 1234},
                }
            )

        with mock.patch("urllib.request.urlopen", side_effect=_fake_gemini):
            out = cb.analyze_youtube_short(
                "https://www.youtube.com/shorts/UKhyH6_XGxI",
                title="구슬 1000개",
                channel_name="책읽는 부엉이들",
                views=133283,
                duration_s=58,
                models=("model-a", "model-b"),
                api_key="secret_test_key",
            )
        self.assertEqual(out["model_used"], "model-b")
        self.assertEqual(out["analysis_md"], "0–3초 훅 분석 결과")
        self.assertEqual(sent[0][1]["contents"][0]["parts"][0]["file_data"]["file_uri"], "https://www.youtube.com/watch?v=UKhyH6_XGxI")
        self.assertEqual(len(sent), 2)

        # Ensure API key is never exposed in aggregated failure error messages
        def _always_503(req, timeout=120.0):
            raise urllib.error.HTTPError(req.full_url, 503, "Unavailable", {}, io.BytesIO(b"key=secret_test_key"))

        with mock.patch("urllib.request.urlopen", side_effect=_always_503):
            with self.assertRaises(RuntimeError) as ctx:
                cb.analyze_youtube_short("UKhyH6_XGxI", models=("model-a",), api_key="secret_test_key")
        self.assertNotIn("secret_test_key", str(ctx.exception))

        # 4) Channel top Shorts filtering (<=180s) and descending view sort
        def _fake_yt(url, tok):
            if url.startswith("channels?"):
                return {
                    "items": [{
                        "id": "UC123",
                        "snippet": {"title": "테스트 채널", "customUrl": "@test"},
                        "statistics": {"subscriberCount": "1000", "viewCount": "50000", "videoCount": "10"},
                        "contentDetails": {"relatedPlaylists": {"uploads": "UU123"}},
                    }]
                }
            if url.startswith("playlistItems?"):
                return {"items": [{"contentDetails": {"videoId": "v1"}}, {"contentDetails": {"videoId": "v2"}}, {"contentDetails": {"videoId": "v3"}}]}
            return {
                "items": [
                    {"id": "v1", "snippet": {"title": "long"}, "statistics": {"viewCount": "999999"}, "contentDetails": {"duration": "PT10M"}},
                    {"id": "v2", "snippet": {"title": "short_low"}, "statistics": {"viewCount": "1000"}, "contentDetails": {"duration": "PT50S"}},
                    {"id": "v3", "snippet": {"title": "short_high"}, "statistics": {"viewCount": "50000"}, "contentDetails": {"duration": "PT1M10S"}},
                ]
            }

        with mock.patch.object(cb, "_yt_get", side_effect=_fake_yt):
            ch_info, top = cb.fetch_channel_top_shorts("UC123", "tok", top_k=2, max_duration_s=180)
        self.assertEqual(ch_info["subscribers"], 1000)
        self.assertEqual([v["video_id"] for v in top], ["v3", "v2"])


if __name__ == "__main__":
    unittest.main()

