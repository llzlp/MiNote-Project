# -*- coding: utf-8 -*-
"""清理中文/繁体翻译中已无默认值声明的冗余条目（ExtraTranslation），并记在 Clara 名下。"""
import io, os, subprocess, sys

ROOT = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project"
GIT = os.path.join(ROOT, "工具", "PortableGit", "cmd", "git.exe")
RES = os.path.join(ROOT, "src", "app", "src", "main", "res")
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


def drop_string(locale, key):
    p = os.path.join(RES, locale, "strings.xml")
    arr = rd(p).split("\n")
    keep = [l for l in arr if ('name="%s"' % key) not in l]
    if len(keep) == len(arr):
        print("跳过（无该条目）:", locale, key)
        return False
    wr(p, "\n".join(keep))
    return True


def drop_array(locale, key):
    p = os.path.join(RES, locale, "arrays.xml")
    arr = rd(p).split("\n")
    idx = [i for i, l in enumerate(arr) if 'name="%s"' % key in l]
    if not idx:
        print("跳过（无该数组）:", locale, key)
        return False
    i = idx[0]
    j = i
    while j < len(arr) and "</string-array>" not in arr[j]:
        j += 1
    del arr[i:j + 1]
    wr(p, "\n".join(arr))
    return True


for loc in ("values-zh-rCN", "values-zh-rTW"):
    if drop_array(loc, "menu_share_ways"):
        commit("chore(i18n): 删除 %s 中已无默认值的 menu_share_ways 数组" % loc)
    for key in ("delete_remind_time_message", "set_remind_time_message", "button_delete", "search"):
        if drop_string(loc, key):
            commit("chore(i18n): 删除 %s 中多余的翻译 %s" % (loc, key))

print("=== 翻译清理完成 ===")
