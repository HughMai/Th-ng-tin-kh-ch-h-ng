"""Publish one approved post's `## Website` section as its công trình page on hungthanhphat.vn.

    python htp/cong-trinh/publish_web.py <post.md> --dry-run   # everything except commit + push
    python htp/cong-trinh/publish_web.py <post.md>             # APPROVED posts only

1. Writes the section to projects/<project>/_bai-viet.md (its `title:` line becomes the page title).
2. Exports every công trình into a fresh worktree of Website-HTP at origin/main, never the main
   checkout, which holds unpushed work.
3. Refuses unless this project's record is the only one that changed, so a stale label in Enki
   can't undo a fix made on the site (records are compared by slug; order is ignored).
4. Commits lib/cong-trinh-data.ts + public/cong-trinh/<project>/ and pushes to main. Vercel
   deploys in about 2 minutes: https://hungthanhphat.vn/cong-trinh/<project>
"""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = Path(os.environ.get("HTP_SITE_REPO") or r"C:\Users\mth97\Website-HTP")
sys.path.insert(0, str(HERE.parent / "content-machine"))
from check_post import parse, problems_of  # noqa: E402

DATA = "lib/cong-trinh-data.ts"


def git(*args, cwd=SITE, check=True):
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if check and p.returncode:
        sys.exit("git %s: %s" % (" ".join(args), (p.stderr or p.stdout).strip()[-400:]))
    return p


def records(path):
    body = path.read_text(encoding="utf-8").split("export const CONG_TRINH: CongTrinh[] = ", 1)[1]
    return {r["slug"]: r for r in json.loads(body.split(";\n\nexport function", 1)[0])}


def changed(old, new):
    return sorted(s for s in old.keys() | new.keys() if old.get(s) != new.get(s))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("post")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    text = Path(a.post).read_text(encoding="utf-8")
    title, head, sec = parse(text)
    project, website = head.get("project"), sec.get("website")
    folder = HERE / "projects" / (project or "-")
    if not (project and website and folder.is_dir()):
        sys.exit("bài cần 'project: <thư mục trong projects/>' và mục '## Website'")
    problems = problems_of(text)
    if problems:
        sys.exit("chưa qua check_post.py:\n  " + "\n  ".join(problems))
    if not a.dry_run and not re.match(r"^#\s*APPROVED", title):
        sys.exit("bài chưa duyệt (dòng đầu phải là '# APPROVED — ...')")

    writeup = folder / "_bai-viet.md"
    before = writeup.read_text(encoding="utf-8") if writeup.exists() else None
    writeup.write_text(website.strip() + "\n", encoding="utf-8")

    git("fetch", "-q", "origin", "main")
    tmp = Path(tempfile.mkdtemp(prefix="htp-site-")) / "site"
    git("worktree", "add", "-q", "--detach", str(tmp), "origin/main")
    try:
        old = records(tmp / DATA)
        p = subprocess.run([sys.executable, str(HERE / "export_to_site.py")], cwd=HERE,
                           env={**os.environ, "HTP_SITE": str(tmp), "PYTHONIOENCODING": "utf-8"},
                           capture_output=True, text=True, encoding="utf-8")
        if p.returncode:
            sys.exit("export_to_site.py lỗi: " + p.stderr[-400:])
        new = records(tmp / DATA)
        diff = changed(old, new)
        if diff != [project]:
            sys.exit("dừng: ngoài %s còn đổi %s. Enki và web lệch nhau, cần người xem." % (project, diff))
        mine = ("public/cong-trinh/%s/" % project, DATA)
        others = [l for l in git("status", "--porcelain", cwd=tmp).stdout.splitlines()
                  if not l[3:].startswith(mine)]
        if others:
            sys.exit("dừng: export đụng file khác: %s" % others[:5])
        print("web: %s · %d ảnh · %s" % (project, len(new[project]["images"]), new[project]["title"]))
        if a.dry_run:
            print("dry-run: không commit, không push.")
            return
        git("add", DATA, "public/cong-trinh/" + project, cwd=tmp)
        git("commit", "-q", "-m", "content(cong-trinh): %s\n\nPage keeper, after Hughie's ok." % new[project]["title"],
            cwd=tmp)
        if git("push", "-q", "origin", "HEAD:main", cwd=tmp, check=False).returncode:
            git("pull", "-q", "--rebase", "origin", "main", cwd=tmp)  # someone pushed meanwhile
            git("push", "-q", "origin", "HEAD:main", cwd=tmp)
        print("web: đã push. Vercel lên trang sau ~2 phút: https://hungthanhphat.vn/cong-trinh/%s" % project)
    finally:
        if a.dry_run:  # leave Enki as it was
            writeup.write_text(before, encoding="utf-8") if before is not None else writeup.unlink()
        git("worktree", "remove", "--force", str(tmp), check=False)
        shutil.rmtree(tmp.parent, ignore_errors=True)


if __name__ == "__main__":
    main()
