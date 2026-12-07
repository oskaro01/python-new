# Twitter / X Media Downloader

A small Python desktop tool: paste a public post link, choose **Videos** or
**Photos**, choose a folder, and click **Download**. No server, account
connection, or database is required for public media. Restart the window after
updating the code.

## Run

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m pip install -U -r my_python_work/side_quests/twitter_video_downloader/requirements.txt
.\.venv\Scripts\python.exe my_python_work/side_quests/twitter_video_downloader/app.py
```

Tkinter comes with the standard Windows Python installer. Downloads default to
your Downloads folder. Keep the window open until the download finishes.

## Sign In With Edge

1. Restart the downloader and set **Login** to **Edge session**.
2. Click **Sign in to X**. This opens X in Edge, not a login form in this app.
3. Sign in normally, and check that you can play the post in Edge.
4. Close all Edge windows without signing out. Keep using the same Windows
   account; do not run the downloader as another user.
5. Paste the post link into the downloader, choose Videos or Photos, and click
   **Download**. No exported cookies file is needed when Edge access works.

The default **Public (no login)** mode does not read browser cookies. Only
selecting **Edge session** and clicking Download lets yt-dlp read Edge's local
cookie store. Browser cookies are held in memory, not exported to a text file
by this mode. Matching cookies are used for authenticated requests.
The app never asks for your password or handles two-factor authentication.

Edge/Windows can lock the database or prevent cookie decryption. The app reports
this as a session error, not a missing video. Fully closing Edge may help with
locks, but does not bypass encryption. Do not disable browser security. If
access still fails, **Cookies file** remains available for your own exported
Netscape-format file. Multiple Edge profiles may also need this alternative.
Login does not guarantee access to deleted, unavailable, or restricted media.

### Cookie Database Locked

If the error says "Could not copy Chrome cookie database", it can still refer
to Edge: yt-dlp shares its Chromium cookie reader between these browsers.
Save browser work, close all Edge and installed X app windows, then use Task
Manager to end any remaining Microsoft Edge processes. Retry Download without
reopening Edge, and do not sign out of X. The app does not stop browser processes.

If copying still fails, use your own exported Cookies file. Decryption/DPAPI
failures are a separate issue: closing windows does not bypass Windows cookie
encryption. Keep browser security enabled. Error popups strip terminal color
codes and explain copying failures separately from decryption failures.

## Limits

- Uses [yt-dlp](https://github.com/yt-dlp/yt-dlp) for extraction and downloading.
- Selects the best available combined MP4 video/audio format, with a fallback
  to another combined format. No separate FFmpeg installation is needed for
  this selection; some higher-quality separate-stream formats are not selected.
- A post containing multiple videos may download multiple files.
- Photos downloads all attached photos from the post, requesting their original
  resolution. Video thumbnails, profile pictures, and quoted-post photos are
  not treated as attached photos. Both `/photo/1` and `/video/1` links are
  normalized to the whole post.
- There is no app-imposed duration or file-size limit, including multi-hour
  recordings. Enough disk space and access to the media are still required.
  The socket timeout applies to stalled network operations, not total duration.
- Metadata lookup tries GraphQL, syndication, then legacy before reporting an
  error. Only metadata is retried across APIs, not a partially downloaded video.
  Unavailable video fragments fail the download rather than silently omitting
  parts of a long recording.
- "No video could be found" means the lookup returned no recognized video;
  it is not a duration check. Alternate lookups may help, but cannot guarantee
  access to every post. A failing link is needed to diagnose a specific case.
- Existing files are not overwritten; unfinished downloads can resume.
- Private, deleted, login-required, or restricted posts may fail. Optionally
  select your own Netscape-format login-cookie text file for posts you are
  authorized to view by selecting **Cookies file**. Browsers are never scanned
  automatically. In cookies-file mode, yt-dlp loads
  and may refresh the selected file; the app does not retain its path after
  closing. Treat cookies like passwords: never share them, upload them to
  chat, or commit them to Git. Cookies do not bypass access restrictions.
- X changes and rate limits can break downloads. Rerun the install command to
  update yt-dlp before retrying. A successful download is not guaranteed.
- Download only content you own or have permission to save.

Photo extraction is a small subclass of yt-dlp's Twitter extractor, reusing its
metadata lookups and HTTP downloader. It uses the extractor's internal
`_extract_status` helper, so future yt-dlp changes may require an adapter update.

## Offline Tests

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s my_python_work/side_quests/twitter_video_downloader/tests -v
```
=======


>> but how do we get the cookies ? 
## best approach >> 
 Yes. Let’s export **only your X cookies** into a file. Your screenshot shows InPrivate; use a normal Edge window for these steps. 

1. Press **Ctrl + N**, open **x.com**, and sign in. Check that the video plays.
2. Install **[Get cookies.txt LOCALLY](https://chromewebstore.google.com/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc)**. Use that exact extension, not a similarly named one. Edge may ask you to allow extensions from other stores. [Microsoft’s instructions](https://support.microsoft.com/en-us/edge/add-turn-off-or-remove-extensions-in-microsoft-edge).
3. While the **x.com tab is active**, click Edge’s **Extensions** button, then open **Get cookies.txt LOCALLY**.
4. Choose **Netscape** format and **Export** for the current site. **Don’t choose “Export All.”** Save it as `x-cookies.txt` in Downloads.
5. In our downloader, set **Login → Cookies file**, click **Browse**, and select that file.
6. Paste the post link and click **Download**. With this method, Edge can remain open.

**Keep that file private:** it contains login-session credentials. Don’t upload it here, share it, or put it in Git. Delete it when you no longer need it.