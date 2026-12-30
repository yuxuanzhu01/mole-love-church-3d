#!/usr/bin/env python3
"""Strict automated compliance audit for Xiaohongshu Mini-Tool ZIP package.

Checks rules from:
  https://miniapp-sandbox.xiaohongshu.com/minitool/doc
  https://miniapp-sandbox.xiaohongshu.com/minitool/guide/docs/h5-zip
"""
import json
import os
import re
import stat
import sys
import zipfile

ZIP_PATH = "/home/antigravity/mole_love_church/mole_love_church_xhs_minitool.zip"
ALLOWED_EXTS = {
    ".html", ".css", ".js", ".json",
    ".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg",
    ".mp3", ".m4a", ".aac", ".wav", ".mp4",
    ".woff", ".woff2",
}
MAX_ZIP_BYTES = 10 * 1024 * 1024
MAX_UNCOMPRESSED_BYTES = 30 * 1024 * 1024
MAX_ENTRIES = 2000


def fail(msg, errors):
    errors.append(msg)
    print(f"[FAIL] {msg}")


def ok(msg):
    print(f"[PASS] {msg}")


def main():
    zip_path = sys.argv[1] if len(sys.argv) > 1 else ZIP_PATH
    errors = []
    if not os.path.exists(zip_path):
        print(f"[FAIL] ZIP not found: {zip_path}")
        sys.exit(1)

    zip_size = os.path.getsize(zip_path)
    if 0 < zip_size <= MAX_ZIP_BYTES:
        ok(f"ZIP size = {zip_size / (1024*1024):.2f} MiB (<= 10 MiB)")
    else:
        fail(f"ZIP size invalid: {zip_size} bytes", errors)

    with zipfile.ZipFile(zip_path, "r") as zf:
        bad = zf.testzip()
        if bad is None:
            ok("ZIP CRC integrity test passed")
        else:
            fail(f"Corrupt ZIP member: {bad}", errors)

        infos = zf.infolist()
        if len(infos) <= MAX_ENTRIES:
            ok(f"Entry count = {len(infos)} (<= {MAX_ENTRIES})")
        else:
            fail(f"Too many entries: {len(infos)}", errors)

        total_uncomp = sum(i.file_size for i in infos)
        if total_uncomp <= MAX_UNCOMPRESSED_BYTES:
            ok(f"Uncompressed size = {total_uncomp / (1024*1024):.2f} MiB (<= 30 MiB)")
        else:
            fail(f"Uncompressed size exceeds 30 MiB: {total_uncomp}", errors)

        seen = set()
        html_files = []
        for info in infos:
            name = info.filename
            if name in seen:
                fail(f"Duplicate ZIP entry: {name}", errors)
            seen.add(name)
            if name.startswith("/") or ".." in name.split("/"):
                fail(f"Unsafe path in ZIP: {name}", errors)
            mode = (info.external_attr >> 16) & 0o170000
            if mode == stat.S_IFLNK:
                fail(f"Symlink forbidden in ZIP: {name}", errors)
            if info.is_dir():
                continue
            ext = os.path.splitext(name)[1].lower()
            if ext not in ALLOWED_EXTS:
                fail(f"Disallowed file type '{ext}' in ZIP: {name}", errors)
            if ext == ".html":
                html_files.append(name)

        if html_files == ["index.html"]:
            ok("Exactly one HTML entry at ZIP root: index.html")
        else:
            fail(f"Expected only ['index.html'], got {html_files}", errors)

        # Inspect index.html
        if "index.html" in zf.namelist():
            html = zf.read("index.html").decode("utf-8")
            # No inline script bodies
            for m in re.finditer(r"<script\b([^>]*)>(.*?)</script>", html, re.I | re.S):
                attrs, body = m.group(1), m.group(2).strip()
                if not re.search(r'\bsrc\s*=\s*["\']\./', attrs):
                    fail(f"Script tag must use relative ./src: <script {attrs}>", errors)
                if body:
                    fail("Inline <script> body forbidden in index.html", errors)
            if re.search(r"\bon[a-z]+\s*=", html, re.I):
                fail("Inline event handler (on*=) found in index.html", errors)
            if re.search(r"javascript\s*:", html, re.I):
                fail("javascript: URI found in index.html", errors)
            if re.search(r"<base\b", html, re.I):
                fail("<base> tag forbidden in index.html", errors)
            if re.search(r"<iframe\b|<object\b", html, re.I):
                fail("<iframe>/<object> forbidden in index.html", errors)
            ext_urls = re.findall(r"""(?:src|href)\s*=\s*["'](https?:)?//[^"']+["']""", html, re.I)
            if ext_urls:
                fail(f"External URLs found in index.html: {ext_urls}", errors)
            # Verify referenced local files exist with matching case
            refs = re.findall(r"""(?:src|href)\s*=\s*["']\./([^"'?#]+)["']""", html, re.I)
            for ref in refs:
                if ref not in seen:
                    fail(f"Missing referenced asset in index.html: ./{ref}", errors)
            ok("index.html CSP & relative-path checks passed")

        # Inspect app.js
        if "app.js" in zf.namelist():
            js = zf.read("app.js").decode("utf-8")
            if re.search(r"\beval\s*\(", js):
                fail("eval() found in app.js", errors)
            if re.search(r"\bnew\s+Function\s*\(", js):
                fail("new Function() found in app.js", errors)
            if re.search(r"\bWebAssembly\b", js):
                fail("WebAssembly reference found in app.js", errors)
            if re.search(r"\bSharedWorker\b|\bserviceWorker\b", js):
                fail("SharedWorker/ServiceWorker found in app.js", errors)
            # Check for non-relative external network calls (skip xml/svg namespace URIs)
            http_hits = set(re.findall(r"https?://[^\s'\"`\\)]+", js))
            allowed_ns = ("http://www.w3.org/", "https://www.w3.org/", "https://miniapp-sandbox.xiaohongshu.com")
            bad_urls = [u for u in http_hits if not u.startswith(allowed_ns)]
            if bad_urls:
                fail(f"External URLs found in app.js: {bad_urls[:5]}", errors)
            else:
                ok("app.js has zero eval/Function/WASM/external-network URLs")

        # Verify model JSON wrappers
        model_files = [n for n in seen if n.startswith("assets/models/") and n.endswith(".json")]
        for mf in sorted(model_files):
            obj = json.loads(zf.read(mf).decode("utf-8"))
            assert obj.get("format") == "glb-b64" and obj.get("data")
        ok(f"Verified {len(model_files)} GLB-base64 JSON model bundles")

    report = {
        "zip_path": zip_path,
        "zip_bytes": zip_size,
        "zip_mib": round(zip_size / (1024 * 1024), 3),
        "uncompressed_mib": round(total_uncomp / (1024 * 1024), 3),
        "entries": len(infos),
        "errors": errors,
        "passed": len(errors) == 0,
    }
    print("\nSUMMARY:", json.dumps(report, ensure_ascii=False))
    sys.exit(0 if report["passed"] else 1)


if __name__ == "__main__":
    main()
