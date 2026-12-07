import importlib.util
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import MagicMock, patch

import yt_dlp
from yt_dlp.cookies import CookieLoadError
from yt_dlp.extractor.twitter import TwitterIE
from yt_dlp.utils import DownloadError


SPEC = importlib.util.spec_from_file_location("twitter_downloader", Path(__file__).parents[1] / "app.py")
app = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(app)


class DownloaderTests(unittest.TestCase):
    def test_accepts_post_links_and_strips_tracking(self):
        for host in ("x.com", "twitter.com", "www.x.com", "mobile.twitter.com"):
            with self.subTest(host=host):
                self.assertEqual(
                    app.validate_url(f" https://{host}/someone/status/12345?s=20#details "),
                    f"https://{host}/someone/status/12345",
                )
        app.validate_url("https://x.com/i/web/status/12345")
        for kind in ("video", "photo"):
            self.assertEqual(
                app.validate_url(f"https://x.com/someone/status/12345/{kind}/1"),
                "https://x.com/someone/status/12345",
            )

    def test_rejects_other_hosts_profiles_and_non_web_urls(self):
        for url in (
            "", "https://x.com/someone", "https://example.com/name/status/123",
            "https://x.com.evil.test/name/status/123", "file:///tmp/video.mp4",
            "https://user@x.com/name/status/123", "https://x.com/name/status/not-a-number",
        ):
            with self.subTest(url=url), self.assertRaises(ValueError):
                app.validate_url(url)

    def test_download_options_and_progress_without_network(self):
        constructor = MagicMock()
        downloader = constructor.return_value.__enter__.return_value
        info = {"id": "123", "duration": 4 * 60 * 60}
        downloader.extract_info.return_value = info
        notify = MagicMock()
        with TemporaryDirectory() as temporary, patch.object(yt_dlp, "YoutubeDL", constructor):
            folder = Path(temporary) / "videos"
            url = "https://x.com/name/status/123"
            app.download_video(url, folder, notify)
            self.assertTrue(folder.is_dir())
            options = constructor.call_args.args[0]
            self.assertFalse(options["overwrites"])
            self.assertEqual(options["format"], "best[ext=mp4]/best")
            self.assertFalse(options["skip_unavailable_fragments"])
            self.assertEqual(options["color"], "never")
            self.assertNotIn("cookiefile", options)
            for limit in ("max_filesize", "match_filter", "download_ranges"):
                self.assertNotIn(limit, options)
            downloader.process_ie_result.assert_called_once_with(info, download=True)
            hook = options["progress_hooks"][0]
            hook({"status": "downloading", "downloaded_bytes": 50, "total_bytes": 100})
            notify.assert_called_with("progress", (50, "Downloading... 50%"))
            hook({"status": "downloading", "downloaded_bytes": 50})
            notify.assert_called_with("progress", (0, "Downloading..."))

    def test_falls_back_when_lookup_reports_no_video(self):
        constructor = MagicMock()
        downloader = constructor.return_value.__enter__.return_value
        downloader.extract_info.side_effect = [DownloadError("No video could be found"), {"id": "123"}]
        with TemporaryDirectory() as folder, patch.object(yt_dlp, "YoutubeDL", constructor):
            app.download_video("https://x.com/name/status/123", Path(folder), MagicMock())
        self.assertEqual(constructor.call_count, 2)
        apis = [call.args[0]["extractor_args"]["twitter"]["api"][0] for call in constructor.call_args_list]
        self.assertEqual(apis, ["graphql", "syndication"])
        downloader.process_ie_result.assert_called_once()

    def test_exhausted_lookups_do_not_report_success(self):
        constructor = MagicMock()
        downloader = constructor.return_value.__enter__.return_value
        downloader.extract_info.side_effect = DownloadError("No video could be found")
        with TemporaryDirectory() as folder, patch.object(yt_dlp, "YoutubeDL", constructor), self.assertRaisesRegex(
            RuntimeError, "not a video-duration limit"
        ):
            app.download_video("https://x.com/name/status/123", Path(folder), MagicMock())
        self.assertEqual(constructor.call_count, 3)
        downloader.process_ie_result.assert_not_called()

    def test_download_failure_is_not_retried_on_another_api(self):
        constructor = MagicMock()
        downloader = constructor.return_value.__enter__.return_value
        downloader.extract_info.return_value = {"id": "123"}
        downloader.process_ie_result.side_effect = DownloadError("Disk full")
        with TemporaryDirectory() as folder, patch.object(yt_dlp, "YoutubeDL", constructor), self.assertRaisesRegex(
            DownloadError, "Disk full"
        ):
            app.download_video("https://x.com/name/status/123", Path(folder), MagicMock())
        self.assertEqual(constructor.call_count, 1)

    def test_real_photo_extractor_and_format_selection_without_network(self):
        status = {"extended_entities": {"media": [
            {"type": "photo", "media_url_https": "https://pbs.twimg.com/media/first.jpg"},
            {"type": "video", "media_url_https": "https://pbs.twimg.com/media/thumbnail.jpg"},
            {"type": "photo", "media_url_https": "https://pbs.twimg.com/media/second.png"},
        ]}}
        downloads = []
        with TemporaryDirectory() as folder, patch.object(
            TwitterIE, "_extract_status", return_value=status
        ), patch.object(yt_dlp.YoutubeDL, "process_info", side_effect=lambda info: downloads.append(dict(info))):
            app.download_photos("https://x.com/name/status/123", Path(folder), MagicMock())
        self.assertEqual(len(downloads), 2)
        self.assertEqual({info["id"] for info in downloads}, {"123-1", "123-3"})
        self.assertTrue(all("name=orig" in info["url"] for info in downloads))

    def test_photo_only_mode_rejects_video_thumbnails(self):
        with TemporaryDirectory() as folder, patch.object(
            TwitterIE, "_extract_status", return_value={"extended_entities": {"media": [
                {"type": "video", "media_url_https": "https://pbs.twimg.com/media/thumbnail.jpg"}
            ]}}
        ), self.assertRaisesRegex(RuntimeError, "No photos"):
            app.download_photos("https://x.com/name/status/123", Path(folder), MagicMock())

    def test_login_cookies_are_opt_in(self):
        with TemporaryDirectory() as folder:
            self.assertNotIn("cookiefile", app.download_options(Path(folder), MagicMock()))
            self.assertNotIn("cookiesfrombrowser", app.download_options(Path(folder), MagicMock()))
            options = app.download_options(Path(folder), MagicMock(), Path(folder) / "cookies.txt")
            self.assertEqual(options["cookiefile"], str(Path(folder) / "cookies.txt"))

    def test_edge_options_do_not_export_a_cookie_file(self):
        with TemporaryDirectory() as folder:
            options = app.download_options(Path(folder), MagicMock(), browser="edge")
            self.assertEqual(options["cookiesfrombrowser"], ("edge",))
            self.assertNotIn("cookiefile", options)
            with self.assertRaises(ValueError):
                app.download_options(Path(folder), MagicMock(), "cookies.txt", browser="edge")

    def test_edge_session_is_forwarded_to_downloader(self):
        constructor = MagicMock()
        downloader = constructor.return_value.__enter__.return_value
        cookie = MagicMock(name="cookie")
        cookie.name, cookie.domain = "auth_token", ".x.com"
        cookie.is_expired.return_value = False
        downloader.cookiejar = [cookie]
        downloader.extract_info.return_value = {"id": "123"}
        with TemporaryDirectory() as folder, patch.object(yt_dlp, "YoutubeDL", constructor):
            app.download_video("https://x.com/name/status/123", Path(folder), MagicMock(), browser="edge")
        self.assertEqual(constructor.call_args.args[0]["cookiesfrombrowser"], ("edge",))
        downloader.process_ie_result.assert_called_once()

    def test_edge_without_login_stops_before_metadata_lookup(self):
        constructor = MagicMock()
        downloader = constructor.return_value.__enter__.return_value
        downloader.cookiejar = []
        with TemporaryDirectory() as folder, patch.object(yt_dlp, "YoutubeDL", constructor), self.assertRaisesRegex(
            RuntimeError, "No signed-in X session"
        ):
            app.download_video("https://x.com/name/status/123", Path(folder), MagicMock(), browser="edge")
        downloader.extract_info.assert_not_called()
        self.assertEqual(constructor.call_count, 1)

    def test_edge_cookie_errors_are_not_retried_as_video_errors(self):
        with TemporaryDirectory() as folder, patch.object(
            yt_dlp, "YoutubeDL", side_effect=CookieLoadError("failed to load cookies")
        ) as constructor, self.assertRaisesRegex(RuntimeError, "Could not read the Edge login session"):
            app.download_video("https://x.com/name/status/123", Path(folder), MagicMock(), browser="edge")
        self.assertEqual(constructor.call_count, 1)

    def test_sign_in_opens_edge_without_reading_any_cookies(self):
        with patch.object(app.webbrowser, "open", return_value=True) as launch:
            app.DownloaderApp.open_login(object())
        launch.assert_called_once_with("microsoft-edge:https://x.com/i/flow/login")

    def test_wrapped_edge_database_error_reaches_worker_as_clear_message(self):
        error = DownloadError(
            "\x1b[0;31mERROR:\x1b[0m \x1b[0;31mERROR:\x1b[0m "
            "Could not copy Chrome cookie database. See https://github.com/yt-dlp/yt-dlp/issues/7271"
        )
        instance = app.DownloaderApp.__new__(app.DownloaderApp)
        instance.events = app.Queue()
        with TemporaryDirectory() as folder, patch.object(
            yt_dlp, "YoutubeDL", side_effect=error
        ) as constructor:
            instance.worker("https://x.com/name/status/123", Path(folder), "Videos", None, "edge")
        events = []
        while not instance.events.empty():
            events.append(instance.events.get_nowait())
        kind, message = events[-1]
        self.assertEqual(kind, "error")
        self.assertIn("Task Manager", message)
        self.assertIn("Save your browser work", message)
        self.assertNotIn("\x1b", message)
        self.assertNotIn("Chrome", message)
        self.assertNotIn("done", [kind for kind, _message in events])
        self.assertEqual(constructor.call_count, 1)

    def test_edge_decryption_error_is_not_reported_as_a_lock(self):
        message = app.download_error_message(DownloadError("Failed to decrypt with DPAPI"), "edge")
        self.assertIn("Windows blocked decryption", message)
        self.assertIn("Do not disable browser security", message)
        self.assertNotIn("Task Manager", message)

    def test_other_errors_lose_terminal_formatting_without_changing_cause(self):
        error = RuntimeError("\x1b[31mERROR:\x1b[0m ERROR: Disk full")
        self.assertEqual(app.download_error_message(error, "edge"), "Disk full")


if __name__ == "__main__":
    unittest.main()
