"""扫描 WorkBuddy skill 目录，输出 JSON 清单。

用法：python scan_skills.py [SKILLS_DIR] [OUT_JSON]
默认 SKILLS_DIR = ~/.workbuddy/skills，OUT_JSON = ./skills_overview.json
"""
import os, sys, json

root = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.expanduser("~"), ".workbuddy", "skills")
out = sys.argv[2] if len(sys.argv) > 2 else "skills_overview.json"


def parse_fm(path):
    try:
        s = open(path, encoding="utf-8-sig").read()
    except Exception as e:
        return {}, 0, "READ_FAIL " + str(e)[:50], 0
    lines = s.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, len(lines), "NO_FRONTMATTER", len(s)
    kv = {}
    for l in lines[1:]:
        if l.strip() == "---":
            break
        if ":" in l:
            k, v = l.split(":", 1)
            kv[k.strip()] = v.strip().strip("'\"")
    return kv, len(lines), "OK", len(s)


rows = []
for name in sorted(os.listdir(root)):
    d = os.path.join(root, name)
    if not os.path.isdir(d):
        continue
    sk = os.path.join(d, "SKILL.md")
    if not os.path.exists(sk):
        rows.append({"dir": name, "status": "NO SKILL.md"})
        continue
    kv, lines, status, chars = parse_fm(sk)
    files = [os.path.relpath(os.path.join(r, f), d) for r, _, fs in os.walk(d) for f in fs]
    code = [f for f in files if os.path.splitext(f)[1].lower() in (".py", ".js", ".mjs", ".sh", ".bat", ".ps1", ".exe")]
    meta = {}
    mp = os.path.join(d, "_skillhub_meta.json")
    if os.path.exists(mp):
        try:
            meta = json.load(open(mp, encoding="utf-8"))
        except Exception:
            pass
    rows.append({
        "dir": name, "name": kv.get("name", ""),
        "description": kv.get("description", "") or kv.get("description_zh", ""),
        "version": kv.get("version", ""), "author": kv.get("author", ""),
        "category": kv.get("category", ""), "lines": lines, "chars": chars,
        "files": len(files), "codeCount": len(code), "status": status,
        "source": {k: meta.get(k) for k in ("skillId", "version", "name", "displayName") if k in meta},
    })

json.dump(rows, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("TOTAL", len(rows), "->", out)
