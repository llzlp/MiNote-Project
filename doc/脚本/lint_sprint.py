# -*- coding: utf-8 -*-
"""按 1 处 = 1 次提交的方式修复 Lint，共 23 次提交。"""
import io, os, re, subprocess, sys

ROOT = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project"
GIT = os.path.join(ROOT, "工具", "PortableGit", "cmd", "git.exe")
SRC = os.path.join(ROOT, "src", "app", "src", "main")
LAYOUT = os.path.join(SRC, "res", "layout")
NAME = "llzlp"
MAIL = "ahhh_wybzdqsm.lw@outlook.com"
ENV = io.open  # 占位，避免误用


def rd(p):
    with io.open(p, encoding="utf-8") as f:
        return f.read()


def wr(p, s):
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def lines(p):
    return rd(p).split("\n")


def wl(p, arr):
    wr(p, "\n".join(arr))


def commit(msg):
    subprocess.run([GIT, "add", "-A"], cwd=ROOT, check=True)
    r = subprocess.run([GIT, "-c", "user.name=" + NAME, "-c", "user.email=" + MAIL,
                        "commit", "-q", "-m", msg], cwd=ROOT)
    if r.returncode != 0:
        print("!! 提交失败:", msg)
        sys.exit(1)
    print("OK", msg)


# 1~15：RtlHardcoded，逐处修改 layout_gravity 的 left/right
RTL = [("note_edit.xml", n) for n in (39, 86, 172, 182, 200, 223, 246, 269, 291, 338, 378, 418, 458)]
RTL += [("note_edit_list_item.xml", 29), ("note_item.xml", 77)]

for i, (fn, no) in enumerate(RTL, 1):
    p = os.path.join(LAYOUT, fn)
    arr = lines(p)
    o = arr[no - 1]
    s = re.sub(r'\bleft\b', "start", o)
    s = re.sub(r'\bright\b', "end", s)
    arr[no - 1] = s
    wl(p, arr)
    commit("fix(rtl): %s 第%d行 layout_gravity 改用 start/end（%d/15）" % (fn, no, i))

# 16：InflateParams（已在工作区完成）
commit("fix(perf): 列表底部视图 inflate 时传入父容器，避免布局参数丢失")

# 17：supportsRtl
p = os.path.join(SRC, "AndroidManifest.xml")
s = rd(p)
s = s.replace('android:requestLegacyExternalStorage="true" >',
              'android:requestLegacyExternalStorage="true"\n        android:supportsRtl="true" >', 1)
wr(p, s)
commit("fix(rtl): 清单文件显式声明 supportsRtl=\"true\"")

# 18~19：RedundantLabel，先删靠后的行，避免行号位移
for no, idx in ((133, "2/2"), (36, "1/2")):
    p = os.path.join(SRC, "AndroidManifest.xml")
    arr = lines(p)
    assert arr[no - 1].strip() == 'android:label="@string/app_name"', arr[no - 1]
    del arr[no - 1]
    wl(p, arr)
    commit("fix(manifest): 移除与 application 重复的 activity label（%s）" % idx)

# 20：UseValueOf
p = os.path.join(SRC, "java", "net", "micode", "notes", "tool", "GTaskManager.java")
if not os.path.exists(p):
    for d, _, fs in os.walk(os.path.join(SRC, "java")):
        for f in fs:
            if f == "GTaskManager.java":
                p = os.path.join(d, f)
arr = lines(p)
arr[609] = arr[609].replace("new Long(", "Long.valueOf(")
wl(p, arr)
commit("fix(perf): 用 Long.valueOf 替代 new Long，避免多余对象创建")

# 21~22：DisableBaselineAlignment
for no, idx in ((175, "1/2"), (299, "2/2")):
    p = os.path.join(LAYOUT, "note_edit.xml")
    arr = lines(p)
    o = arr[no - 1]
    assert o.rstrip().endswith(">"), o
    arr[no - 1] = o.rstrip()[:-1] + ' android:baselineAligned="false">'
    wl(p, arr)
    commit("fix(perf): note_edit.xml 第%d行容器关闭基线对齐（%s）" % (no, idx))

# 23：ButtonCase
p = os.path.join(SRC, "res", "values", "strings.xml")
arr = lines(p)
assert "datetime_dialog_cancel" in arr[127], arr[127]
arr[127] = arr[127].replace(">cancel<", ">Cancel<")
wl(p, arr)
commit("fix(i18n): 取消按钮文案首字母大写，符合 Android 规范")

print("=== 完成 23 次提交 ===")
