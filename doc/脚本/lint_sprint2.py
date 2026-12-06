# -*- coding: utf-8 -*-
"""第二段：继续逐处修复 Lint（8 次提交）。"""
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


# 1. InflateParams：设置页头部传入 ListView 作为父容器
p = os.path.join(SRC, "java", "net", "micode", "notes", "ui", "NotesPreferenceActivity.java")
s = rd(p)
s = s.replace("inflate(R.layout.settings_header, null)",
              "inflate(R.layout.settings_header, getListView(), false)", 1)
wr(p, s)
commit("fix(perf): 设置页头部 inflate 时传入父容器")

# 2. supportsRtl
p = os.path.join(SRC, "AndroidManifest.xml")
s = rd(p)
s = s.replace('android:requestLegacyExternalStorage="true" >',
              'android:requestLegacyExternalStorage="true"\n        android:supportsRtl="true" >', 1)
wr(p, s)
commit('fix(rtl): 清单文件显式声明 supportsRtl="true"')

# 3~4. RedundantLabel
for no, idx in ((133, "2/2"), (36, "1/2")):
    p = os.path.join(SRC, "AndroidManifest.xml")
    arr = rd(p).split("\n")
    if arr[no - 1].strip() != 'android:label="@string/app_name"':
        print("!! 行内容不符:", no, arr[no - 1])
        sys.exit(1)
    del arr[no - 1]
    wr(p, "\n".join(arr))
    commit("fix(manifest): 移除与 application 重复的 activity label（%s）" % idx)

# 5. UseValueOf
p = os.path.join(SRC, "java", "net", "micode", "notes", "tool", "GTaskManager.java")
if not os.path.exists(p):
    for d, _, fs in os.walk(os.path.join(SRC, "java")):
        for f in fs:
            if f == "GTaskManager.java":
                p = os.path.join(d, f)
arr = rd(p).split("\n")
target = arr[609]
if "new Long(" in target:
    arr[609] = target.replace("new Long(", "Long.valueOf(")
    wr(p, "\n".join(arr))
    commit("fix(perf): 用 Long.valueOf 替代 new Long，避免多余对象创建")
else:
    print("UseValueOf 行内容:", target.strip())
    print("跳过 UseValueOf")

# 6~7. DisableBaselineAlignment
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

# 8. ButtonCase
p = os.path.join(SRC, "res", "values", "strings.xml")
arr = rd(p).split("\n")
if "datetime_dialog_cancel" in arr[127]:
    arr[127] = arr[127].replace(">cancel<", ">Cancel<")
    wr(p, "\n".join(arr))
    commit("fix(i18n): 取消按钮文案首字母大写，符合 Android 规范")
else:
    print("ButtonCase 行内容:", arr[127].strip())
    sys.exit(1)

print("=== 第二段完成 ===")
