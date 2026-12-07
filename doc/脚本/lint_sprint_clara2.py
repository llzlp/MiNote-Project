# -*- coding: utf-8 -*-
"""第二批：清理未使用资源 + 修字符串拼接。全部署名 Clara416768。"""
import io, os, re, subprocess, sys

ROOT = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project"
GIT = os.path.join(ROOT, "工具", "PortableGit", "cmd", "git.exe")
SRC = os.path.join(ROOT, "src", "app", "src", "main")
RES = os.path.join(SRC, "res")
JUI = os.path.join(SRC, "java", "net", "micode", "notes", "ui")
NAME, MAIL = "Clara416768", "3095879511@qq.com"


def rd(p):
    with io.open(p, encoding="utf-8") as f:
        return f.read()


def wr(p, s):
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def commit(msg):
    subprocess.run([GIT, "add", "-A"], cwd=ROOT, check=True)
    r = subprocess.run([GIT, "-c", "user.name=" + NAME, "-c", "user.email=" + MAIL,
                        "commit", "-q", "-m", msg], cwd=ROOT)
    if r.returncode != 0:
        print("!! 提交失败:", msg)
        sys.exit(1)
    print("OK", msg)


def referenced(kind, name):
    """在源码与资源中查找是否还有引用（R.kind.name 或 @kind/name）"""
    pats = [r"R\.%s\.%s\b" % (kind, name), r"@%s/%s\b" % (kind, name)]
    for base in (SRC,):
        for d, _, fs in os.walk(base):
            for f in fs:
                if not f.endswith((".java", ".xml")):
                    continue
                p = os.path.join(d, f)
                try:
                    t = rd(p)
                except Exception:
                    continue
                for pat in pats:
                    if re.search(pat, t):
                        return True
    return False


def delete_block(path, tag, name, label):
    arr = rd(path).split("\n")
    idx = [i for i, l in enumerate(arr) if 'name="%s"' % name in l and "<%s" % tag in l]
    if not idx:
        print("!! 未找到资源:", name)
        return False
    i = idx[0]
    if arr[i].rstrip().endswith("/>") or ("</%s>" % tag) in arr[i]:
        del arr[i]
    else:
        j = i
        while j < len(arr) and ("</%s>" % tag) not in arr[j]:
            j += 1
        del arr[i:j + 1]
    wr(path, "\n".join(arr))
    return True


UNUSED = [
    ("array", "menu_share_ways", os.path.join(RES, "values", "arrays.xml")),
    ("string", "delete_remind_time_message", os.path.join(RES, "values", "strings.xml")),
    ("string", "set_remind_time_message", os.path.join(RES, "values", "strings.xml")),
    ("string", "button_delete", os.path.join(RES, "values", "strings.xml")),
    ("string", "search", os.path.join(RES, "values", "strings.xml")),
    ("plurals", "search_results_title", os.path.join(RES, "values", "strings.xml")),
    ("string", "menu_night_mode", os.path.join(RES, "values", "strings.xml")),
    ("string", "word_count_limit_hint", os.path.join(RES, "values", "strings.xml")),
    ("style", "HighlightTextAppearancePrimary", os.path.join(RES, "values", "styles.xml")),
    ("style", "HighlightTextAppearanceSecondary", os.path.join(RES, "values", "styles.xml")),
]

for kind, name, path in UNUSED:
    if referenced(kind, name):
        print("跳过（仍被引用）:", name)
        continue
    if delete_block(path, kind, name, name):
        commit("chore(res): 删除未使用的 %s 资源 %s" % (kind, name))

# 删除未使用的图片
png = os.path.join(RES, "drawable-hdpi", "delete.png")
if not os.path.exists(png):
    for d, _, fs in os.walk(RES):
        if "delete.png" in fs:
            png = os.path.join(d, "delete.png")
            break
if os.path.exists(png) and not referenced("drawable", "delete"):
    os.remove(png)
    commit("chore(res): 删除未使用的 delete.png 图片资源")

# SetTextI18n（2 处）
p = os.path.join(JUI, "NotesListItem.java")
s = rd(p)
old1 = ('mTitle.setText(context.getString(R.string.call_record_folder_name)\n'
        '                    + context.getString(R.string.format_folder_files_count, data.getNotesCount()));')
new1 = ('mTitle.setText(context.getString(R.string.format_call_record_folder,\n'
        '                    context.getString(R.string.call_record_folder_name),\n'
        '                    context.getString(R.string.format_folder_files_count, data.getNotesCount())));')
if old1 not in s:
    print("!! 未匹配到第 1 处拼接")
    sys.exit(1)
s = s.replace(old1, new1, 1)
wr(p, s)
sp = os.path.join(RES, "values", "strings.xml")
sx = rd(sp)
sx = sx.replace("</resources>", '    <string name="format_call_record_folder">%1$s%2$s</string>\n</resources>', 1)
wr(sp, sx)
commit("fix(i18n): 通话记录文件夹标题改用占位符资源，避免字符串拼接")

s = rd(p)
old2 = ('mTitle.setText(data.getSnippet()\n'
        '                        + context.getString(R.string.format_folder_files_count,\n'
        '                                data.getNotesCount()));')
new2 = ('mTitle.setText(context.getString(R.string.format_folder_title,\n'
        '                        data.getSnippet(),\n'
        '                        context.getString(R.string.format_folder_files_count,\n'
        '                                data.getNotesCount())));')
if old2 not in s:
    print("!! 未匹配到第 2 处拼接")
    sys.exit(1)
s = s.replace(old2, new2, 1)
wr(p, s)
sx = rd(sp)
sx = sx.replace("</resources>", '    <string name="format_folder_title">%1$s %2$s</string>\n</resources>', 1)
wr(sp, sx)
commit("fix(i18n): 文件夹标题改用占位符资源，避免字符串拼接")

print("=== 第二批完成 ===")
