# -*- coding: utf-8 -*-
"""第三段：RedundantLabel / UseValueOf / baselineAligned / ButtonCase（6 次提交）。"""
import io, os, subprocess, sys

ROOT = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project"
GIT = os.path.join(ROOT, "工具", "PortableGit", "cmd", "git.exe")
SRC = os.path.join(ROOT, "src", "app", "src", "main")
LAYOUT = os.path.join(SRC, "res", "layout")
NAME, MAIL = "llzlp", "ahhh_wybzdqsm.lw@outlook.com"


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


# RedundantLabel：定位 activity 内的重复 label
p = os.path.join(SRC, "AndroidManifest.xml")
for idx in ("2/2", "1/2"):
    arr = rd(p).split("\n")
    hits = [i for i, l in enumerate(arr) if l.strip() == 'android:label="@string/app_name"']
    # 排除 application 自身的那一行（其后若干行内出现 <activity 之前的第一个）
    hits = hits[1:] if len(hits) > 2 else hits
    if not hits:
        print("!! 未找到 activity label")
        sys.exit(1)
    del arr[hits[-1]]
    wr(p, "\n".join(arr))
    commit("fix(manifest): 移除与 application 重复的 activity label（%s）" % idx)

# UseValueOf
p = os.path.join(SRC, "java", "net", "micode", "notes", "tool", "GTaskManager.java")
if not os.path.exists(p):
    for d, _, fs in os.walk(os.path.join(SRC, "java")):
        for f in fs:
            if f == "GTaskManager.java":
                p = os.path.join(d, f)
arr = rd(p).split("\n")
line = arr[609]
if "new Long(" in line:
    arr[609] = line.replace("new Long(", "Long.valueOf(")
    wr(p, "\n".join(arr))
    commit("fix(perf): 用 Long.valueOf 替代 new Long，避免多余对象创建")
else:
    print("UseValueOf 实际内容:", line.strip())
    sys.exit(1)

# DisableBaselineAlignment
for no, idx in ((175, "1/2"), (299, "2/2")):
    p = os.path.join(LAYOUT, "note_edit.xml")
    arr = rd(p).split("\n")
    o = arr[no - 1]
    if not o.rstrip().endswith(">"):
        print("!! 该行不以 > 结尾:", no, o)
        sys.exit(1)
    arr[no - 1] = o.rstrip()[:-1] + ' android:baselineAligned="false">'
    wr(p, "\n".join(arr))
    commit("fix(perf): note_edit.xml 第%d行容器关闭基线对齐（%s）" % (no, idx))

# ButtonCase
p = os.path.join(SRC, "res", "values", "strings.xml")
arr = rd(p).split("\n")
if "datetime_dialog_cancel" in arr[127]:
    arr[127] = arr[127].replace(">cancel<", ">Cancel<")
    wr(p, "\n".join(arr))
    commit("fix(i18n): 取消按钮文案首字母大写，符合 Android 规范")
else:
    print("ButtonCase 实际内容:", arr[127].strip())
    sys.exit(1)

print("=== 第三段完成 ===")
