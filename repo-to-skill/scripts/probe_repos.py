"""探查文档仓库的分支、许可与 md 规模（repo-to-skill 配套）。

用法：python probe_repos.py OWNER/REPO [OWNER/REPO ...]
"""
import sys, json, collections, urllib.request

if len(sys.argv) < 2:
    sys.exit("用法: python probe_repos.py OWNER/REPO [OWNER/REPO ...]")

opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def api(url):
    with opener.open(urllib.request.Request(url, headers={"User-Agent": "WorkBuddy"}), timeout=30) as r:
        return json.load(r)


for repo in sys.argv[1:]:
    meta = api("https://api.github.com/repos/" + repo)
    branch = meta["default_branch"]
    tree = api("https://api.github.com/repos/%s/git/trees/%s?recursive=1" % (repo, branch))
    blobs = [(t["path"], t.get("size", 0)) for t in tree["tree"] if t["type"] == "blob"]
    mds = [(p, s) for p, s in blobs if p.lower().endswith(".md")]
    print("=" * 70)
    print(repo, "| branch:", branch, "| license:", (meta.get("license") or {}).get("spdx_id"), "| blobs:", len(blobs))
    tops = collections.Counter(p.split("/")[0] if "/" in p else "(root)" for p, _ in blobs)
    print("  顶层:", dict(tops.most_common(14)))
    print("  md 文件:", len(mds), "| md 总字节:", sum(s for _, s in mds))
    dirs = collections.Counter("/".join(p.split("/")[:2]) if "/" in p else "(root)" for p, _ in mds)
    print("  md 按目录:", dict(dirs.most_common(14)))
    print("  根文件:", [p for p, _ in blobs if "/" not in p][:20])
