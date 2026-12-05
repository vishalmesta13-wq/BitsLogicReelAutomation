import unittest
from unittest.mock import MagicMock, patch
from datetime import datetime
from run_bitslogic_reel import verify_channel, next_publish_time, category_for, LOCAL_TZ, CONFIG, parse_youtube_token, youtube_service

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
        for hour, minute, slot, category in [(8,30,"09:00","Technology facts"), (12,30,"13:00","AI tools and free websites"), (17,30,"18:00","Mobile tricks and technology news")]:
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

if __name__ == "__main__":
    unittest.main()
