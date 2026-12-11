import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime
from run_bitslogic_reel import verify_channel, next_publish_time, category_for, LOCAL_TZ, CONFIG, parse_youtube_token, youtube_service, generate_script, india_trends, validate_script, slot_time_for_day, plan_scheduled_slot, slot_marker, remote_slot_exists

class ValidationTests(unittest.TestCase):
    def channel(self, ids):
        api = MagicMock()
        api.channels.return_value.list.return_value.execute.return_value = {"items": [{"id": i} for i in ids]}
        return api

    def test_correct_channel(self):
        api = self.channel([CONFIG["youtubeChannelId"]])
        self.assertEqual(verify_channel(api), CONFIG["youtubeChannelId"])
        api.videos.assert_not_called()

    def test_wrong_or_missing_channel(self):
        for ids in [[], ["UC" + "x"*22], [CONFIG["youtubeChannelId"], "UC" + "x"*22]]:
            api = self.channel(ids)
            with self.assertRaises(RuntimeError):
                verify_channel(api)
            api.videos.assert_not_called()

    def test_api_failure(self):
        api = self.channel([])
        api.channels.return_value.list.return_value.execute.side_effect = Exception("denied")
        with self.assertRaises(RuntimeError):
            verify_channel(api)
        api.videos.assert_not_called()

    def test_daily_slots(self):
        for hour, minute, slot, category in [(8,30,"09:00","India gaming and technology trends"), (12,30,"13:00","GTA 6 and GTA 5"), (17,30,"18:00","BGMI, Free Fire and mobile gaming")]:
            with patch.dict("os.environ", {"REEL_SLOT":slot}):
                target = next_publish_time(datetime(2027,1,1,hour,minute,tzinfo=LOCAL_TZ), {})
                self.assertEqual(target.strftime("%H:%M"), slot)
                self.assertEqual(category_for(target), category)

    def test_token_json_formats(self):
        import json
        raw = json.dumps({"refresh_token": "dummy-test-only"})
        for value in [raw, "  " + raw + "\n", "\ufeff" + raw, json.dumps(raw)]:
            self.assertEqual(parse_youtube_token(value)["refresh_token"], "dummy-test-only")

    def test_invalid_token_is_redacted(self):
        for value in ["", "not-json-private-test", "[]", "{}"]:
            with self.assertRaises(RuntimeError) as ctx:
                parse_youtube_token(value)
            self.assertIn("AUTH_CONFIG", str(ctx.exception))
            self.assertNotIn("not-json-private-test", str(ctx.exception))

    def test_refresh_error_is_redacted(self):
        with patch.dict("os.environ", {"YOUTUBE_TOKEN_JSON": '{"refresh_token":"dummy"}', "YT_CLIENT_ID":"dummy", "YT_CLIENT_SECRET":"dummy"}), patch("run_bitslogic_reel.Credentials") as credentials:
            credentials.return_value.refresh.side_effect = Exception("invalid_scope private-test-value")
            with self.assertRaises(RuntimeError) as ctx:
                youtube_service()
            self.assertIn("AUTH_REFRESH: invalid_scope", str(ctx.exception))
            self.assertNotIn("private-test-value", str(ctx.exception))

    def test_hindi_fallback_categories(self):
        with patch.dict("os.environ", {"ANTHROPIC_API_KEY": ""}):
            for slot in CONFIG["publish"]["slots"]:
                item, sources = generate_script({}, slot["category"], [])
                self.assertEqual(item["language"], "hi")
                self.assertEqual(item["category"], slot["category"])
                self.assertTrue(sources)
                self.assertRegex(item["narration"], r"[\u0900-\u097F]")
                with self.assertRaises(RuntimeError):
                    validate_script(item, {item["hook"].casefold()})

    def test_trend_metadata_only(self):
        api = MagicMock()
        api.videos.return_value.list.return_value.execute.return_value = {"items":[{"snippet":{"title":"GTA VI discussion"}}]}
        self.assertTrue(india_trends(api))
        api.videos.return_value.insert.assert_not_called()

    def test_preparation_window_and_bounded_recovery(self):
        from datetime import timedelta
        for hour in (9,13,18):
            slot = datetime(2027,1,1,hour,0,tzinfo=LOCAL_TZ)
            self.assertEqual(plan_scheduled_slot(slot-timedelta(hours=2),slot,{}),slot)
            # Primary GitHub cron runs 1h53 before publication; it must not be rejected as too early.
            self.assertEqual(plan_scheduled_slot(slot-timedelta(hours=1, minutes=53),slot,{}),slot)
            self.assertIsNone(plan_scheduled_slot(slot-timedelta(hours=1, minutes=51),slot,{}))
            late = plan_scheduled_slot(slot+timedelta(minutes=45),slot,{})
            self.assertEqual(late,slot+timedelta(minutes=70))
            self.assertEqual(plan_scheduled_slot(slot+timedelta(hours=1, minutes=38),slot,{}),slot+timedelta(hours=2, minutes=3))
            self.assertEqual(plan_scheduled_slot(slot+timedelta(hours=2, minutes=30),slot,{}),slot+timedelta(hours=2, minutes=55))
            self.assertEqual(category_for(slot), CONFIG["publish"]["slots"][(9,13,18).index(hour)]["category"])
            self.assertIsNone(plan_scheduled_slot(slot+timedelta(hours=3),slot,{}))
            self.assertIsNone(plan_scheduled_slot(slot+timedelta(days=1),slot,{}))
            self.assertIsNone(plan_scheduled_slot(slot-timedelta(hours=3),slot,{}))
            ledger = {"used":[{"video_id":"test","slot_for":slot.isoformat(),"scheduled_for":late.isoformat()}]}
            self.assertIsNone(plan_scheduled_slot(slot+timedelta(minutes=50),slot,ledger))

    def test_remote_slot_reconciliation(self):
        slot = datetime(2027,1,1,9,0,tzinfo=LOCAL_TZ)
        api = MagicMock()
        api.channels.return_value.list.return_value.execute.return_value = {"items":[{"id":CONFIG["youtubeChannelId"],"contentDetails":{"relatedPlaylists":{"uploads":"UU-test"}}}]}
        api.playlistItems.return_value.list.return_value.execute.return_value = {"items":[{"contentDetails":{"videoId":"test"}}]}
        api.videos.return_value.list.return_value.execute.return_value = {"items":[{"id":"test","snippet":{"description":"Example\n"+slot_marker(slot)}}]}
        self.assertTrue(remote_slot_exists(api,slot))
        api.videos.return_value.list.return_value.execute.return_value = {"items":[{"id":"test","snippet":{"description":"No marker"}}]}
        self.assertFalse(remote_slot_exists(api,slot))
        api.videos.return_value.list.return_value.execute.return_value = {"items":[]}
        with self.assertRaises(RuntimeError):
            remote_slot_exists(api,slot)
        api.videos.return_value.insert.assert_not_called()

    def test_media_requires_gameplay_and_licensed_image(self):
        import json, tempfile
        from pathlib import Path
        from media_assets import select_media_assets
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "media/gameplay/gta6"
            folder.mkdir(parents=True)
            (folder / "own-recording.mp4").write_bytes(b"test")
            licensed = root / "media/licensed"
            licensed.mkdir(parents=True)
            (licensed / "screenshot.jpg").write_bytes(b"test")
            entry = {"path":"media/licensed/screenshot.jpg","games":["gta6"],"commercial_use":True,"license_url":"https://example.com/license","attribution":"Test creator"}
            (licensed / "manifest.json").write_text(json.dumps({"assets":[entry]}))
            selected = select_media_assets("GTA 6 and GTA 5", root)
            self.assertEqual(len(selected["videos"]), 1)
            self.assertEqual(len(selected["images"]), 1)

    def test_missing_gameplay_uses_original_visual_fallback(self):
        import tempfile
        from pathlib import Path
        from media_assets import select_media_assets
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            selected = select_media_assets("GTA 6 and GTA 5", root)
            self.assertEqual(selected["videos"], [])
            self.assertEqual(selected["images"], [])
            self.assertTrue(selected["use_original_visuals"])

    def test_original_visual_fallback_builds_without_external_assets(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from media_assets import build_visual_track
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch("media_assets.subprocess.run"):
                build_visual_track({"videos": [], "images": []}, root / "out.mp4", root)
            generated = list(root.glob("original-visual-*.jpg"))
            self.assertEqual(len(generated), 3)
            self.assertTrue(all(p.stat().st_size > 1000 for p in generated))
            concat = (root / "visual-concat.txt").read_text(encoding="utf-8")
            self.assertEqual(len(concat.splitlines()), 3)

    def test_visual_track_writes_real_newlines_in_concat_list(self):
        import tempfile
        from pathlib import Path
        from unittest.mock import patch
        from media_assets import build_visual_track
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / "clip.mp4"
            image = root / "image.jpg"
            video.write_bytes(b"test")
            image.write_bytes(b"test")
            with patch("media_assets.subprocess.run"):
                build_visual_track({"videos":[video], "images":[image]}, root / "out.mp4", root)
            concat = (root / "visual-concat.txt").read_text(encoding="utf-8")
            self.assertEqual(len(concat.splitlines()), 2)
            self.assertNotIn("\\n", concat)

    def test_licensed_creator_gameplay_can_be_used(self):
        import json, tempfile
        from pathlib import Path
        from media_assets import select_media_assets
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            licensed = root / "media/licensed"
            licensed.mkdir(parents=True)
            (licensed / "creator-clip.mp4").write_bytes(b"test")
            (licensed / "licensed-image.jpg").write_bytes(b"test")
            assets = [
                {"path":"media/licensed/creator-clip.mp4","media_type":"video","games":["bgmi"],"commercial_use":True,"license_url":"https://example.com/video-license","attribution":"Creator — clip"},
                {"path":"media/licensed/licensed-image.jpg","media_type":"image","games":["bgmi"],"commercial_use":True,"license_url":"https://example.com/image-license","attribution":"Image creator"}
            ]
            (licensed / "manifest.json").write_text(json.dumps({"assets":assets}))
            selected = select_media_assets("BGMI, Free Fire and mobile gaming", root)
            self.assertEqual([p.name for p in selected["videos"]], ["creator-clip.mp4"])
            self.assertEqual([p.name for p in selected["images"]], ["licensed-image.jpg"])
            self.assertTrue(any("Creator" in credit for credit in selected["credits"]))

if __name__ == "__main__":
    unittest.main()
