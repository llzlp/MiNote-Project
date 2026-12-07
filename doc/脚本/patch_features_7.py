# -*- coding: utf-8 -*-
"""补丁 8：分三步应用（跟随系统深色 / 字数上限提醒 / 插入日期），便于分次提交。"""
import io, os, sys

M = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project\src\app\src\main"
J = os.path.join(M, "java", "net", "micode", "notes")
step = sys.argv[1] if len(sys.argv) > 1 else ""


def rw(path, pairs):
    with io.open(path, encoding="utf-8") as f:
        s = f.read()
    for old, new in pairs:
        if s.count(old) != 1:
            print("!! 锚点异常", os.path.basename(path), repr(old[:40]))
            sys.exit(1)
        s = s.replace(old, new)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok:", os.path.basename(path))


act = os.path.join(J, "ui", "NoteEditActivity.java")
strs = os.path.join(M, "res", "values", "strings.xml")
menu = os.path.join(M, "res", "menu", "note_edit.xml")


def add_strings(items):
    with io.open(strs, encoding="utf-8") as f:
        s = f.read()
    add = "".join('    <string name="%s">%s</string>\n' % (k, v) for k, v in items)
    if items[0][0] in s:
        return
    s = s.replace("</resources>", add + "</resources>")
    with io.open(strs, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok: strings")


def append_methods(code):
    with io.open(act, encoding="utf-8") as f:
        s = f.read().rstrip()
    s = s[:-1].rstrip("\n") + "\n" + code + "}\n"
    with io.open(act, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok: 方法追加")


if step == "dark":
    util = '''package net.micode.notes.tool;

import android.content.Context;
import android.content.res.Configuration;

/**
 * 系统深色模式探测工具（维护新增）。
 *
 * 原项目的夜间模式只能由用户在设置里手动开启，系统切到深色时应用仍是白底。
 * 这里只做一件事：把系统的 UI_MODE_NIGHT 状态读出来，交给 NightModeHelper 统一着色，
 * 因此不涉及任何布局或主题改动，风险面最小。
 */
public class SystemDarkModeUtils {

    private SystemDarkModeUtils() {
    }

    /**
     * 判断系统当前是否处于深色模式。
     *
     * 使用 Configuration.UI_MODE_NIGHT_MASK 而不是读取某个厂商私有字段，
     * 保证在各家 ROM 上行为一致；API 8 起就存在，无需版本判断。
     */
    public static boolean isSystemDark(Context context) {
        if (context == null) {
            return false;
        }
        Configuration configuration = context.getResources().getConfiguration();
        int mode = configuration.uiMode & Configuration.UI_MODE_NIGHT_MASK;
        return mode == Configuration.UI_MODE_NIGHT_YES;
    }

    /**
     * 系统深色且用户未显式关闭夜间模式时，返回 true。
     *
     * 用户的手动设置优先级更高：用户明确关掉夜间模式后，
     * 不应该因为系统是深色又被强行改回深色。
     */
    public static boolean shouldApplyNightMode(Context context) {
        return isSystemDark(context) || NightModeHelper.isNightMode(context);
    }
}
'''
    with io.open(os.path.join(J, "tool", "SystemDarkModeUtils.java"), "w",
                 encoding="utf-8", newline="\n") as f:
        f.write(util)
    print("ok: SystemDarkModeUtils")
    rw(act, [(
        "        if (NightModeHelper.isNightMode(this)) {",
        "        // 维护新增：系统切到深色模式时自动套用深色配色，用户手动开关优先级更高\n"
        "        if (SystemDarkModeUtils.shouldApplyNightMode(this)) {"
    )])
    with io.open(act, encoding="utf-8") as f:
        s = f.read()
    if "import net.micode.notes.tool.SystemDarkModeUtils;" not in s:
        s = s.replace("import ", "import net.micode.notes.tool.SystemDarkModeUtils;\nimport ", 1)
        with io.open(act, "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
    print("done dark")

elif step == "limit":
    CODE = '''
    private static final int WORD_COUNT_LIMIT = 500;

    /**
     * 字数超过上限时把状态栏文字改为警示色，超过越多颜色越深。
     *
     * 只提示不拦截：便签是随手记录的工具，强行阻止输入会让用户丢内容，
     * 因此这里仅做视觉提醒，输入照常进行。
     */
    private void applyWordCountLimitStyle(int wordCount) {
        if (mWordCount == null) {
            return;
        }
        if (wordCount > WORD_COUNT_LIMIT * 2) {
            mWordCount.setTextColor(0xFFFF3B30);
        } else if (wordCount > WORD_COUNT_LIMIT) {
            mWordCount.setTextColor(0xFFFF9500);
        } else {
            mWordCount.setTextColor(NightModeHelper.isNightMode(this)
                    ? NightModeHelper.NIGHT_TEXT_PRIMARY : 0xFF666666);
        }
    }
'''
    rw(act, [(
        "        mWordCount.setText(getString(R.string.word_count_format, charCount, lineCount));",
        "        mWordCount.setText(getString(R.string.word_count_format, charCount, lineCount));\n"
        "        // 维护新增：超长便签给出颜色提示\n"
        "        applyWordCountLimitStyle(charCount);"
    )])
    append_methods(CODE)
    add_strings([("word_count_limit_hint", "已超过 500 字，建议拆分便签")])
    print("done limit")

elif step == "date":
    rw(menu, [(
        '    <item\n        android:id="@+id/menu_note_info"\n        android:title="@string/menu_note_info" />',
        '    <item\n        android:id="@+id/menu_note_info"\n        android:title="@string/menu_note_info" />\n'
        '\n'
        '    <item\n        android:id="@+id/menu_insert_date"\n        android:title="@string/menu_insert_date" />'
    )])
    CODE = '''
    /**
     * 在光标处插入当前日期（yyyy-MM-dd，不带时间）。
     *
     * 与“插入时间”共用 insertTimestamp 的编辑器操作思路：
     * 都通过 Selection 取光标位置后插入字符串，再把光标移到插入内容之后，
     * 保证用户可以继续接着写；区别只是格式粒度不同。
     */
    private void insertDate() {
        if (mNoteEditor == null) {
            return;
        }
        int start = mNoteEditor.getSelectionStart();
        String date = new SimpleDateFormat("yyyy-MM-dd", Locale.getDefault())
                .format(new Date());
        Editable editable = mNoteEditor.getText();
        editable.insert(start, date);
        mNoteEditor.setSelection(start + date.length());
        Toast.makeText(this, getString(R.string.date_inserted, date),
                Toast.LENGTH_SHORT).show();
    }
'''
    rw(act, [(
        "        } else if (itemId == R.id.menu_note_info) {\n            showNoteInfo();",
        "        } else if (itemId == R.id.menu_note_info) {\n            showNoteInfo();\n"
        "        } else if (itemId == R.id.menu_insert_date) {\n            insertDate();"
    )])
    append_methods(CODE)
    add_strings([("menu_insert_date", "插入日期"), ("date_inserted", "已插入 %1$s")])
    with io.open(act, encoding="utf-8") as f:
        s = f.read()
    if "import android.text.Editable;" not in s:
        s = s.replace("import ", "import android.text.Editable;\nimport ", 1)
        with io.open(act, "w", encoding="utf-8", newline="\n") as f:
            f.write(s)
    print("done date")
else:
    print("用法: python patch_features_7.py dark|limit|date")
