# -*- coding: utf-8 -*-
"""补丁 6：便签信息对话框。"""
import io, os, sys

M = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project\src\app\src\main"
J = os.path.join(M, "java", "net", "micode", "notes")


def patch(path, pairs):
    with io.open(path, encoding="utf-8") as f:
        s = f.read()
    for old, new in pairs:
        if s.count(old) != 1:
            print("!! 锚点异常:", os.path.basename(path), repr(old[:40]))
            sys.exit(1)
        s = s.replace(old, new)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok:", os.path.basename(path))


patch(os.path.join(M, "res", "menu", "note_edit.xml"), [(
    '    <item\n        android:id="@+id/menu_duplicate"\n        android:title="@string/menu_duplicate" />',
    '    <item\n        android:id="@+id/menu_duplicate"\n        android:title="@string/menu_duplicate" />\n'
    '\n'
    '    <item\n        android:id="@+id/menu_note_info"\n        android:title="@string/menu_note_info" />'
)])

METHODS = '''
    private static final String[] NOTE_INFO_PROJECTION = new String[] {
            Notes.NoteColumns.CREATED_DATE, Notes.NoteColumns.MODIFIED_DATE, Notes.NoteColumns.PINNED
    };

    /**
     * 弹出“便签信息”对话框：字数、行数、段落数、字符数、预计阅读时长、创建与修改时间、置顶状态。
     *
     * 统计在内存里遍历一次正文完成，不查 data 表——正文此时已经在 WorkingNote 中，
     * 再查一次库只会产生一次多余的 IPC。元信息（时间与置顶）才走一次轻量投影查询。
     */
    private void showNoteInfo() {
        getWorkingText();
        String content = mWorkingNote.getContent();
        if (content == null) {
            content = "";
        }
        int chars = content.length();
        int words = 0;
        int lines = 1;
        int paragraphs = 0;
        boolean lastIsBlank = true;
        for (int i = 0; i < chars; i++) {
            char c = content.charAt(i);
            if (c == '\\n') {
                lines++;
            }
            if (!Character.isWhitespace(c)) {
                words++;
                lastIsBlank = false;
            } else if (c == '\\n' && !lastIsBlank) {
                paragraphs++;
                lastIsBlank = true;
            }
        }
        if (!lastIsBlank) {
            paragraphs++;
        }
        // 按成人阅读约每分钟 300 字估算，至少显示 1 分钟
        int minutes = Math.max(1, (int) Math.ceil(words / 300.0));

        String created = "-";
        String modified = "-";
        Cursor cursor = null;
        try {
            cursor = getContentResolver().query(
                    ContentUris.withAppendedId(Notes.CONTENT_NOTE_URI, mWorkingNote.getNoteId()),
                    NOTE_INFO_PROJECTION, null, null, null);
            if (cursor != null && cursor.moveToFirst()) {
                created = formatDateTime(cursor.getLong(0));
                modified = formatDateTime(cursor.getLong(1));
                mPinned = cursor.getInt(2) == 1;
            }
        } finally {
            if (cursor != null) {
                cursor.close();
            }
        }

        String message = getString(R.string.note_info_format, words, lines, paragraphs, chars, minutes,
                created, modified,
                getString(mPinned ? R.string.note_info_pinned : R.string.note_info_unpinned));
        new AlertDialog.Builder(this)
                .setTitle(R.string.menu_note_info)
                .setMessage(message)
                .setPositiveButton(android.R.string.ok, null)
                .show();
    }

    /**
     * 把毫秒时间戳格式化为 yyyy-MM-dd HH:mm，非法值统一显示为短横线。
     */
    private String formatDateTime(long millis) {
        if (millis <= 0) {
            return "-";
        }
        SimpleDateFormat format = new SimpleDateFormat("yyyy-MM-dd HH:mm", Locale.getDefault());
        return format.format(new Date(millis));
    }
'''

act = os.path.join(J, "ui", "NoteEditActivity.java")
patch(act, [(
    "        } else if (itemId == R.id.menu_duplicate) {\n            duplicateNote();",
    "        } else if (itemId == R.id.menu_duplicate) {\n            duplicateNote();\n"
    "        } else if (itemId == R.id.menu_note_info) {\n            showNoteInfo();"
)])

with io.open(act, encoding="utf-8") as f:
    s = f.read().rstrip()
s = s[:-1].rstrip("\n") + "\n" + METHODS + "}\n"
with io.open(act, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
print("ok: NoteEditActivity 方法")

with io.open(act, encoding="utf-8") as f:
    s = f.read()
need = ["java.text.SimpleDateFormat", "java.util.Date", "java.util.Locale"]
add = [i for i in need if ("import %s;" % i) not in s]
if add:
    s = s.replace("import ", "\n".join("import %s;" % i for i in add) + "\nimport ", 1)
    with io.open(act, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("补 import:", add)

strs = os.path.join(M, "res", "values", "strings.xml")
with io.open(strs, encoding="utf-8") as f:
    s = f.read()
if "note_info_format" not in s:
    s = s.replace("</resources>",
                  '    <string name="menu_note_info">便签信息</string>\n'
                  '    <string name="note_info_format">字数：%1$d\\n行数：%2$d\\n段落数：%3$d\\n'
                  '字符数（含空白）：%4$d\\n预计阅读：约 %5$d 分钟\\n创建时间：%6$s\\n'
                  '修改时间：%7$s\\n置顶状态：%8$s</string>\n'
                  '    <string name="note_info_pinned">已置顶</string>\n'
                  '    <string name="note_info_unpinned">未置顶</string>\n'
                  "</resources>")
    with io.open(strs, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok: strings.xml")
print("done")
