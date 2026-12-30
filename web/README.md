# Preview the user guide

From the repository root with uv and Python 3.11+ available, run these commands in order. The build replaces `web/build/` using only `guide.txt`, `activity.svg`, `style.css` and the shared Python layout. Tests inspect that output and exercise invalid in-memory variants.

```sh
uv run --no-project python web/build.py
uv run --no-project python web/test.py
uv run --no-project python -m http.server 8000 --bind 127.0.0.1 --directory web/build
```

Open <http://127.0.0.1:8000/prose-voice/>. At phone width, focus Guide menu and press Enter to reach the page links. Stop the server with Ctrl+C.
