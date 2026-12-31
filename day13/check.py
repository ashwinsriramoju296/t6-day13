import os, re, sys, urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
files = [f for f in os.listdir(BASE) if os.path.isfile(os.path.join(BASE, f))]

ok = True
# 1. every file non-empty
for f in files:
    p = os.path.join(BASE, f)
    if os.path.getsize(p) == 0:
        print("FAIL empty file:", f)
        ok = False
    else:
        print("OK non-empty:", f, os.path.getsize(p), "bytes")

# 2. collect http links
links = set()
for f in files:
    p = os.path.join(BASE, f)
    with open(p, encoding="utf-8", errors="replace") as fh:
        txt = fh.read()
    for m in re.finditer(r"https?://[^\s)\"'>]+", txt):
        links.add(m.group(0).rstrip(".,;"))

print("Found", len(links), "links")

import urllib.error
def check_url(u):
    # try HEAD then GET; treat 403 as host blocking bots (not a broken link)
    last = None
    for method in ("HEAD", "GET"):
        try:
            if method == "HEAD":
                req = urllib.request.Request(u, method="HEAD")
                with urllib.request.urlopen(req, timeout=20) as r:
                    code = r.getcode()
            else:
                with urllib.request.urlopen(u, timeout=20) as r:
                    code = r.getcode()
            if code < 400:
                return code, None
            if code == 403:
                return 403, "host blocks bots"
            return code, "http error"
        except urllib.error.HTTPError as e:
            if e.code == 403:
                return 403, "host blocks bots"
            if e.code < 400:
                return e.code, None
            last = e
        except Exception as e:
            last = e
    if isinstance(last, urllib.error.HTTPError):
        return last.code, str(last)
    return None, str(last)

bad = []
for u in sorted(links):
    code, err = check_url(u)
    if err and code != 403:
        bad.append((u, err))
        print("ERR", u, err)
    elif code == 403:
        print("WARN 403 (host blocks bots, link not proven broken):", u)
    else:
        print("OK", code, u)

if bad:
    print("FAILED links:", len(bad))
    ok = False
else:
    print("All links OK (403s are host bot-blocks, not broken links)")

# 3. expected files
expected = {"EP037.md", "EP038.md", "EP039.md", "state.json", "check.py"}
missing = expected - set(files)
if missing:
    print("MISSING files:", missing)
    ok = False
else:
    print("All expected files present")

sys.exit(0 if ok else 1)
