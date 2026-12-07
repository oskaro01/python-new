"""Small desktop downloader for public Twitter/X videos and photos."""

from pathlib import Path
from queue import Empty, Queue
import re
from threading import Thread
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from urllib.parse import urlsplit
import webbrowser


def validate_url(value: str) -> str:
    """Accept post links only, not arbitrary downloader-supported URLs."""
    parsed = urlsplit(value.strip())
    if (
        parsed.scheme not in {"http", "https"}
        or parsed.netloc.lower() not in {
            "x.com", "www.x.com", "mobile.x.com",
            "twitter.com", "www.twitter.com", "mobile.twitter.com",
        }
        or not re.fullmatch(
            r"/(?:[A-Za-z0-9_]+|i/web)/status/[0-9]+(?:/(?:video|photo)/[0-9]+)?/?",
            parsed.path,
        )
    ):
        raise ValueError("Paste a Twitter/X post link, such as https://x.com/name/status/123456.")
    # Gallery links can point at a photo's index rather than a video's index.
    # Always inspect the whole post for the selected media type.
    path = re.sub(r"/(?:video|photo)/[0-9]+/?$", "", parsed.path)
    return f"https://{parsed.netloc.lower()}{path}"


def download_error_message(error: Exception, browser=None) -> str:
    from yt_dlp.utils import remove_terminal_sequences

    message = remove_terminal_sequences(str(error))
    lowered = message.lower()
    if browser == "edge" and "could not copy" in lowered and "cookie database" in lowered:
        return (
            "Edge's cookie database could not be copied. It may still be locked by Edge.\n\n"
            "Save your browser work and close every Edge window, including installed X app "
            "windows. In Task Manager, end any remaining Microsoft Edge processes, then "
            "retry Download without reopening Edge. Do not sign out of X.\n\n"
            "If it still fails, use your own exported Cookies file instead. "
            "The downloader will not force-close Edge or change its security settings."
        )
    if browser == "edge" and ("dpapi" in lowered or "failed to decrypt" in lowered):
        return (
            "Windows blocked decryption of the Edge login cookies. This is different from "
            "a locked database; closing Edge may not fix it.\n\n"
            "Run the downloader under the same Windows account as Edge. If that still "
            "fails, use your own exported Cookies file. Do not disable browser security."
        )
    return re.sub(r"^(?:ERROR:\s*)+", "", message)


def download_options(folder: Path, notify, cookie_file=None, browser=None) -> dict:
    if browser not in {None, "edge"}:
        raise ValueError("Only Edge browser sessions are supported.")
    if browser and cookie_file:
        raise ValueError("Choose either an Edge session or a cookies file, not both.")
    folder.mkdir(parents=True, exist_ok=True)

    def progress(data):
        if data["status"] == "downloading":
            total = data.get("total_bytes") or data.get("total_bytes_estimate")
            downloaded = data.get("downloaded_bytes", 0)
            percent = min(100, downloaded * 100 / total) if total else 0
            label = f"Downloading... {percent:.0f}%" if total else "Downloading..."
            notify("progress", (percent, label))
        elif data["status"] == "finished":
            notify("progress", (100, "Finishing..."))

    options = {
        # A combined video/audio format avoids a separate FFmpeg installation.
        "format": "best[ext=mp4]/best",
        "outtmpl": str(folder / "%(id)s - %(title).90s.%(ext)s"),
        "windowsfilenames": True,
        "overwrites": False,
        "continuedl": True,
        "socket_timeout": 20,
        "retries": 2,
        "fragment_retries": 2,
        "skip_unavailable_fragments": False,
        "quiet": True,
        "color": "never",
        "noprogress": True,
        "progress_hooks": [progress],
    }
    if cookie_file:
        options["cookiefile"] = str(cookie_file)
    if browser:
        options["cookiesfrombrowser"] = (browser,)
    return options


def download_with_fallback(url: str, folder: Path, notify, photos=False, cookie_file=None, browser=None) -> None:
    import yt_dlp
    from yt_dlp.cookies import CookieLoadError
    from yt_dlp.utils import DownloadError, update_url_query

    options = download_options(folder, notify, cookie_file, browser)
    if photos:
        from yt_dlp.extractor.twitter import TwitterIE

        class TwitterPhotosIE(TwitterIE):
            """Reuse yt-dlp's Twitter authentication, APIs and file downloader."""

            IE_NAME = "twitter:photos"

            def _real_extract(self, source):
                post_id = self._match_id(source)
                status = self._extract_status(post_id)
                media = (status.get("extended_entities") or {}).get("media") or []
                entries = []
                for index, item in enumerate(media, 1):
                    if item.get("type") != "photo":
                        continue
                    image_url = item.get("media_url_https") or item.get("media_url")
                    if not image_url:
                        continue
                    extension = urlsplit(image_url).path.rsplit(".", 1)[-1].lower()
                    if extension not in {"jpg", "jpeg", "png", "webp", "gif"}:
                        continue
                    entries.append({
                        "id": f"{post_id}-{index}",
                        "title": f"photo-{index}",
                        "url": update_url_query(
                            self._proto_relative_url(image_url, scheme="https:"), {"name": "orig"}
                        ),
                        "ext": extension,
                    })
                if not entries:
                    raise DownloadError("No photos could be found in this post")
                return self.playlist_result(entries, post_id)

        options["format"] = "best"

    last_error = None
    # Retry metadata only. Never restart a large download on a different API.
    for api in ("graphql", "syndication", "legacy"):
        attempt_options = {**options, "extractor_args": {"twitter": {"api": [api]}}}
        notify("progress", (0, f"Finding {'photos' if photos else 'video'} ({api})..."))
        try:
            with yt_dlp.YoutubeDL(attempt_options) as downloader:
                if browser and not any(
                    cookie.name == "auth_token"
                    and cookie.domain.lstrip(".") in {"x.com", "twitter.com"}
                    and not cookie.is_expired()
                    for cookie in downloader.cookiejar
                ):
                    raise RuntimeError(
                        "No signed-in X session was found in Edge. Sign in to X in Edge, "
                        "then close Edge without signing out and retry. If you use multiple "
                        "Edge profiles, an exported cookies file may be needed."
                    )
                extractor_key = None
                if photos:
                    downloader.add_info_extractor(TwitterPhotosIE(downloader))
                    extractor_key = TwitterPhotosIE.ie_key()
                try:
                    info = downloader.extract_info(url, download=False, ie_key=extractor_key)
                    if not info:
                        raise DownloadError("X returned no media information")
                except DownloadError as error:
                    last_error = error
                    continue
                downloader.process_ie_result(info, download=True)
                return
        except CookieLoadError as error:
            if not browser:
                raise RuntimeError("Could not load the cookies file. Choose a valid Netscape-format file.") from error
            raise RuntimeError(
                "Could not read the Edge login session. Sign in to X in Edge, fully close "
                "Edge, then retry under the same Windows account. If Windows blocks cookie "
                "decryption, use the Cookies file option instead. Do not disable browser security."
            ) from error
    raise RuntimeError(
        "X did not provide accessible media through any supported lookup. "
        "This is not a video-duration limit. The post may need login, be restricted, "
        "or use an unsupported layout. If you can view it while signed in, select "
        "Edge session or your own exported login-cookie file and retry. Otherwise try updating yt-dlp.\n\n"
        f"Last error: {last_error}"
    )


def download_video(url: str, folder: Path, notify, cookie_file=None, browser=None) -> None:
    download_with_fallback(url, folder, notify, cookie_file=cookie_file, browser=browser)


def download_photos(url: str, folder: Path, notify, cookie_file=None, browser=None) -> None:
    download_with_fallback(url, folder, notify, photos=True, cookie_file=cookie_file, browser=browser)


class DownloaderApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Twitter / X Media Downloader")
        self.root.geometry("600x490")
        self.root.minsize(420, 490)
        self.events = Queue()
        self.busy = False
        self.url = tk.StringVar()
        self.folder = tk.StringVar(value=str(Path.home() / "Downloads"))
        self.status = tk.StringVar(value="Ready")
        self.media_type = tk.StringVar(value="Videos")
        self.cookie_file = tk.StringVar()
        self.login_source = tk.StringVar(value="Public (no login)")

        frame = ttk.Frame(root, padding=18)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(0, weight=1)
        ttk.Label(frame, text="Twitter / X post link").grid(row=0, column=0, sticky="w")
        self.link_input = ttk.Entry(frame, textvariable=self.url)
        self.link_input.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(6, 16))
        self.link_input.focus_set()
        ttk.Label(frame, text="Save to").grid(row=2, column=0, sticky="w")
        self.folder_input = ttk.Entry(frame, textvariable=self.folder)
        self.folder_input.grid(row=3, column=0, sticky="ew", pady=(6, 16))
        self.browse_button = ttk.Button(frame, text="Browse...", command=self.browse)
        self.browse_button.grid(row=3, column=1, padx=(8, 0), pady=(6, 16))
        self.download_button = ttk.Button(frame, text="Download", command=self.start)
        self.media_select = ttk.Combobox(
            frame, textvariable=self.media_type, values=("Videos", "Photos"), state="readonly", width=12
        )
        self.media_select.grid(row=4, column=0, columnspan=2, sticky="w", pady=(0, 12))
        ttk.Label(frame, text="Login").grid(row=5, column=0, sticky="w")
        self.login_select = ttk.Combobox(
            frame, textvariable=self.login_source,
            values=("Public (no login)", "Edge session", "Cookies file"), state="readonly",
        )
        self.login_select.grid(row=6, column=0, sticky="ew", pady=(6, 12))
        self.login_select.bind("<<ComboboxSelected>>", lambda _event: self.update_login_controls())
        self.login_button = ttk.Button(frame, text="Sign in to X", command=self.open_login)
        self.login_button.grid(row=6, column=1, padx=(8, 0), pady=(6, 12))
        ttk.Label(frame, text="Cookies file (optional)").grid(row=7, column=0, sticky="w")
        self.cookie_input = ttk.Entry(frame, textvariable=self.cookie_file)
        self.cookie_input.grid(row=8, column=0, sticky="ew", pady=(6, 12))
        self.cookie_button = ttk.Button(frame, text="Browse...", command=self.browse_cookies)
        self.cookie_button.grid(row=8, column=1, padx=(8, 0), pady=(6, 12))
        self.download_button.grid(row=9, column=0, columnspan=2, sticky="ew")
        self.progress = ttk.Progressbar(frame, maximum=100)
        self.progress.grid(row=10, column=0, columnspan=2, sticky="ew", pady=(14, 6))
        ttk.Label(frame, textvariable=self.status).grid(row=11, column=0, columnspan=2, sticky="w")
        self.controls = (
            self.link_input, self.folder_input, self.browse_button, self.download_button,
            self.media_select, self.cookie_input, self.cookie_button, self.login_select, self.login_button
        )
        self.update_login_controls()
        self.root.bind("<Return>", lambda _event: self.start())
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.after(100, self.poll)

    def browse(self):
        selected = filedialog.askdirectory(parent=self.root, title="Save media to")
        if selected:
            self.folder.set(selected)

    def browse_cookies(self):
        selected = filedialog.askopenfilename(
            parent=self.root, title="Select your own Netscape-format login cookies",
            filetypes=[("Cookie text files", "*.txt"), ("All files", "*.*")],
        )
        if selected:
            self.cookie_file.set(selected)

    def update_login_controls(self):
        file_enabled = not self.busy and self.login_source.get() == "Cookies file"
        for control in (self.cookie_input, self.cookie_button):
            control.state(["!disabled"] if file_enabled else ["disabled"])
        edge_enabled = not self.busy and self.login_source.get() == "Edge session"
        self.login_button.state(["!disabled"] if edge_enabled else ["disabled"])

    def open_login(self):
        try:
            if not webbrowser.open("microsoft-edge:https://x.com/i/flow/login"):
                raise RuntimeError("Could not open Edge.")
        except Exception:
            messagebox.showerror("Open Edge", "Open https://x.com in Edge and sign in there.", parent=self.root)

    def start(self):
        if self.busy:
            return
        try:
            url = validate_url(self.url.get())
            if not self.folder.get().strip():
                raise ValueError("Choose a folder to save the media.")
            folder = Path(self.folder.get().strip()).expanduser().resolve()
            if folder.exists() and not folder.is_dir():
                raise ValueError("The save location must be a folder.")
            browser = "edge" if self.login_source.get() == "Edge session" else None
            cookie_file = None
            if self.login_source.get() == "Cookies file":
                if not self.cookie_file.get().strip():
                    raise ValueError("Choose a cookies file, or select Public (no login).")
                cookie_file = Path(self.cookie_file.get().strip()).expanduser()
            if cookie_file and not cookie_file.is_file():
                raise ValueError("Choose an existing cookies file, or leave that field empty.")
        except ValueError as error:
            messagebox.showerror("Check input", str(error), parent=self.root)
            return
        self.busy = True
        for control in self.controls:
            control.state(["disabled"])
        self.progress["value"] = 0
        self.status.set("Finding media...")
        # Network work stays off the Tk thread; only poll() updates widgets.
        Thread(target=self.worker, args=(url, folder, self.media_type.get(), cookie_file, browser), daemon=True).start()

    def worker(self, url, folder, media_type, cookie_file, browser):
        try:
            download = download_photos if media_type == "Photos" else download_video
            download(
                url, folder, lambda kind, value: self.events.put((kind, value)),
                cookie_file=cookie_file, browser=browser,
            )
        except ImportError:
            self.events.put(("error", "Missing dependency: install this folder's requirements.txt first."))
        except Exception as error:
            self.events.put(("error", download_error_message(error, browser)))
        else:
            self.events.put(("done", None))

    def poll(self):
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "progress":
                    self.progress["value"], label = value
                    self.status.set(label)
                else:
                    self.busy = False
                    for control in self.controls:
                        control.state(["!disabled"])
                    self.update_login_controls()
                    if kind == "done":
                        self.progress["value"] = 100
                        self.status.set("Done. Media saved in the selected folder.")
                    else:
                        self.status.set("Download failed. See the error message.")
                        messagebox.showerror("Download failed", value, parent=self.root)
        except Empty:
            pass
        self.root.after(100, self.poll)

    def close(self):
        if self.busy and not messagebox.askyesno(
            "Download in progress", "Close anyway? An unfinished .part file may remain.", parent=self.root
        ):
            return
        self.root.destroy()


if __name__ == "__main__":
    window = tk.Tk()
    DownloaderApp(window)
    window.mainloop()
