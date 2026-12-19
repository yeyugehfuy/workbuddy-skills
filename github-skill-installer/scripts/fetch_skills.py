"""按 trees API 清单批量下载 GitHub skill 文件。

用法：
  python fetch_skills.py <OWNER/REPO> <输出目录> [--prefix PREFIX ...]

清代理直连，保留中文文件名，已存在且非空的文件跳过（断点续传）。
"""
import sys, os, json, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

if len(sys.argv) < 3:
    sys.exit("用法: python fetch_skills.py OWNER/REPO OUTDIR [--prefix PREFIX ...]")

repo, out_dir = sys.argv[1], sys.argv[2]
prefixes = sys.argv[3:] or [""]
opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def api(url):
    with opener.open(urllib.request.Request(url, headers={"User-Agent": "WorkBuddy"}), timeout=30) as r:
        return json.load(r)


def fetch(url, dest):
    with opener.open(urllib.request.Request(url, headers={"User-Agent": "WorkBuddy"}), timeout=35) as r:
        data = r.read()
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    with open(dest, "wb") as f:
        f.write(data)
    return len(data)


meta = api("https://api.github.com/repos/" + repo)
branch = meta["default_branch"]
tree = api("https://api.github.com/repos/%s/git/trees/%s?recursive=1" % (repo, branch))
blobs = [t["path"] for t in tree["tree"] if t["type"] == "blob"]
picked = sorted({p for p in blobs if any(p.startswith(x) for x in prefixes)})

todo = []
for p in picked:
    dest = os.path.join(out_dir, p.replace("/", os.sep))
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        continue
    todo.append((p, dest))


def job(item):
    p, dest = item
    url = "https://raw.githubusercontent.com/%s/%s/%s" % (repo, branch, urllib.parse.quote(p, safe="/"))
    return p, fetch(url, dest)


total, fails = 0, []
with ThreadPoolExecutor(max_workers=12) as pool:
    futures = [pool.submit(job, it) for it in todo]
    for fut in as_completed(futures):
        try:
            total += fut.result()[1]
        except Exception as e:
            fails.append(str(e)[:100])

print("repo:", repo, "| branch:", branch)
print("picked:", len(picked), "| downloaded:", len(todo), "| bytes:", total, "| failures:", len(fails))
for e in fails[:10]:
    print("  FAIL", e)
