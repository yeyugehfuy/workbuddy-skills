"""并发拉取仓库 md 正文到 references/，生成索引与来源标记。

用法：python build_skill.py <OWNER/REPO> <输出目录> [--exclude 前缀 ...]
默认排除图片等非 md、.github/、docs/en/ 英文重复版。
"""
import sys, os, json, collections, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import date

if len(sys.argv) < 3:
    sys.exit("用法: python build_skill.py OWNER/REPO OUTDIR [--exclude PREFIX ...]")

repo, root = sys.argv[1], sys.argv[2]
excludes = sys.argv[3:] or [".github/", "docs/en/"]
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


def title_of(path):
    try:
        for line in open(path, encoding="utf-8").read(600).splitlines():
            t = line.strip()
            if t.startswith("#"):
                return t.lstrip("#").strip()[:70]
    except Exception:
        pass
    return ""


meta = api("https://api.github.com/repos/" + repo)
branch = meta["default_branch"]
tree = api("https://api.github.com/repos/%s/git/trees/%s?recursive=1" % (repo, branch))
sha = tree.get("sha", "")[:12]
blobs = [(t["path"], t.get("size", 0)) for t in tree["tree"] if t["type"] == "blob"]
picked = [p for p, _ in blobs if p.lower().endswith(".md") and not any(p.startswith(x) for x in excludes)]

refdir = os.path.join(root, "references")
todo = []
for p in picked:
    dest = os.path.join(refdir, p.replace("/", os.sep))
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        continue
    todo.append((p, dest))


def job(item):
    p, dest = item
    url = "https://raw.githubusercontent.com/%s/%s/%s" % (repo, branch, urllib.parse.quote(p, safe="/"))
    return fetch(url, dest)


total, fails = 0, []
with ThreadPoolExecutor(max_workers=12) as pool:
    futures = [pool.submit(job, it) for it in todo]
    for fut in as_completed(futures):
        try:
            total += fut.result()
        except Exception as e:
            fails.append(str(e)[:100])

rows = []
for dirpath, _, files in os.walk(refdir):
    for f in sorted(files):
        if f.lower().endswith(".md") and f != "_INDEX.md":
            full = os.path.join(dirpath, f)
            rows.append((os.path.relpath(full, refdir).replace(os.sep, "/"), title_of(full)))

groups = collections.OrderedDict()
for rel, t in sorted(rows):
    groups.setdefault("/".join(rel.split("/")[:-1]) if "/" in rel else "(root)", []).append((rel, t))

lines = ["# 本地正文索引", "", "快照日期：%s　来源 commit：`%s`" % (date.today().isoformat(), sha), "",
         "共 %d 篇。先按目录/标题定位，再读取对应文件；不要一次读完整个目录。" % len(rows), ""]
for sub, items in groups.items():
    lines.append("## `%s`（%d）" % (sub, len(items)))
    for rel, t in items:
        lines.append("- `%s`%s" % (rel, ("　— " + t) if t else ""))
    lines.append("")
os.makedirs(refdir, exist_ok=True)
open(os.path.join(refdir, "_INDEX.md"), "w", encoding="utf-8").write("\n".join(lines))
json.dump({"repo": repo, "branch": branch, "commit": sha, "snapshottedAt": date.today().isoformat(), "files": len(rows)},
          open(os.path.join(root, "_SOURCE.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)

print("repo:", repo, "| picked:", len(picked), "| downloaded:", len(todo), "| bytes:", total, "| failures:", len(fails))
print("indexed:", len(rows))
for e in fails[:10]:
    print("  FAIL", e)
