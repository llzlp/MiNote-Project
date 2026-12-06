# -*- coding: utf-8 -*-
"""第二批 Lint 修复：全部记在 Clara416768 名下，一处一提交。"""
import io, os, re, subprocess, sys

ROOT = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project"
GIT = os.path.join(ROOT, "工具", "PortableGit", "cmd", "git.exe")
SRC = os.path.join(ROOT, "src", "app", "src", "main")
J = os.path.join(SRC, "java", "net", "micode", "notes")
NAME, MAIL = "Clara416768", "3095879511@qq.com"


def rd(p):
    with io.open(p, encoding="utf-8") as f:
        return f.read()


def wr(p, s):
    with io.open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)


def sub1(p, old, new):
    s = rd(p)
    if old not in s:
        print("!! 未找到目标文本:", old[:60])
        sys.exit(1)
    wr(p, s.replace(old, new, 1))


def commit(msg):
    subprocess.run([GIT, "add", "-A"], cwd=ROOT, check=True)
    r = subprocess.run([GIT, "-c", "user.name=" + NAME, "-c", "user.email=" + MAIL,
                        "commit", "-q", "-m", msg], cwd=ROOT)
    if r.returncode != 0:
        print("!! 提交失败:", msg)
        sys.exit(1)
    print("OK", msg)


note_edit = rd(os.path.join(SRC, "res", "layout", "note_edit.xml")).split("\n")

# 1. Orientation：note_edit.xml 第 89 行的 LinearLayout 补竖排方向
p = os.path.join(SRC, "res", "layout", "note_edit.xml")
arr = rd(p).split("\n")
if arr[88].strip() != "<LinearLayout":
    print("!! 89 行不符:", arr[88])
    sys.exit(1)
arr[88] = arr[88].rstrip() + ' android:orientation="vertical"'
wr(p, "\n".join(arr))
commit("fix(layout): note_edit.xml 嵌套 LinearLayout 显式声明 vertical 方向")

# 2. ContentDescription：note_edit.xml 第 60 行 ImageButton 补描述
arr = rd(p).split("\n")
if arr[59].strip() != "<ImageButton":
    print("!! 60 行不符:", arr[59])
    sys.exit(1)
arr[59] = arr[59].rstrip() + '\n                android:contentDescription="@string/image_desc"'
wr(p, "\n".join(arr))
commit("fix(a11y): 便签编辑页 ImageButton 补充 contentDescription")

# 3. WrongConstant：去掉 setVisibility 里多余的减号
p = os.path.join(J, "ui", "NoteEditActivity.java")
s = rd(p)
s2 = re.sub(r"setVisibility\(\s*-\s*View\.VISIBLE\)", "setVisibility(View.VISIBLE)", s)
if s2 == s:
    print("!! 未匹配到 setVisibility 异常")
    sys.exit(1)
wr(p, s2)
commit("fix(ui): 修正背景选择按钮 setVisibility 调用中多余的减号")

# 4. UnspecifiedImmutableFlag：编辑页闹钟 PendingIntent
sub1(p, "PendingIntent.getBroadcast(this, 0, intent, 0)",
     "PendingIntent.getBroadcast(this, 0, intent,\n"
     "                    PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE)")
commit("fix(security): 闹钟 PendingIntent 声明 FLAG_IMMUTABLE")

# 5. UnspecifiedImmutableFlag：开机广播恢复闹钟
p2 = os.path.join(J, "ui", "AlarmInitReceiver.java")
sub1(p2, "PendingIntent.getBroadcast(context, 0, sender, 0)",
     "PendingIntent.getBroadcast(context, 0, sender,\n"
     "                            PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE)")
commit("fix(security): 开机恢复闹钟的 PendingIntent 声明 FLAG_IMMUTABLE")

# 6. NotificationPermission：清单补 POST_NOTIFICATIONS
p3 = os.path.join(SRC, "AndroidManifest.xml")
sub1(p3, "<application",
     '<uses-permission android:name="android.permission.POST_NOTIFICATIONS" />\n\n    <application')
commit("fix(notify): 清单声明 POST_NOTIFICATIONS 权限")

# 7. AlwaysShowAction：菜单改为 ifRoom
p4 = os.path.join(SRC, "res", "menu", "note_list_options.xml")
sub1(p4, 'android:showAsAction="always|withText"', 'android:showAsAction="ifRoom|withText"')
commit("fix(ui): 便签列表菜单改用 ifRoom，避免窄屏按钮被挤掉")

# 8~9. DefaultLocale：两处 toLowerCase 指定 Locale.ROOT
p5 = os.path.join(J, "gtask", "remote", "GTaskClient.java")
s = rd(p5)
if "import java.util.Locale;" not in s:
    s = s.replace("import java.util.ArrayList;", "import java.util.ArrayList;\nimport java.util.Locale;", 1)
    if "import java.util.Locale;" not in s:
        s = s.replace("public class", "import java.util.Locale;\n\npublic class", 1)
    wr(p5, s)
s = rd(p5)
wr(p5, s.replace("toLowerCase()", "toLowerCase(Locale.ROOT)", 1))
commit("fix(i18n): 账号域名判断使用 Locale.ROOT（第 1 处）")
s = rd(p5)
wr(p5, s.replace("toLowerCase()", "toLowerCase(Locale.ROOT)", 1))
commit("fix(i18n): 账号域名判断使用 Locale.ROOT（第 2 处）")

# 10. Autofill：对话框输入框不参与自动填充
p6 = os.path.join(SRC, "res", "layout", "dialog_edit_text.xml")
arr = rd(p6).split("\n")
i = [k for k, l in enumerate(arr) if l.strip() == "<EditText"][0]
arr[i] = arr[i].rstrip() + '\n    android:importantForAutofill="no"'
wr(p6, "\n".join(arr))
commit("fix(a11y): 对话框输入框显式声明不参与自动填充")

# 11. TextFields：对话框输入框补 inputType
arr = rd(p6).split("\n")
i = [k for k, l in enumerate(arr) if l.strip() == "<EditText"][0]
arr[i] = arr[i].rstrip() + '\n    android:inputType="textMultiLine"'
wr(p6, "\n".join(arr))
commit("fix(input): 对话框输入框补充 inputType 声明")

# 12. ClickableViewAccessibility：重写 performClick
p7 = os.path.join(J, "ui", "NoteEditText.java")
s = rd(p7)
anchor = "    @Override\n    public boolean onTouchEvent(MotionEvent event) {"
if anchor not in s:
    print("!! 未找到 onTouchEvent")
    sys.exit(1)
s = s.replace(anchor,
              "    @Override\n    public boolean performClick() {\n"
              "        // 供无障碍服务感知点击，避免只在 onTouchEvent 里处理手势\n"
              "        return super.performClick();\n    }\n\n" + anchor, 1)
wr(p7, s)
commit("fix(a11y): NoteEditText 重写 performClick，支持无障碍点击")

print("=== 第二批完成 ===")
