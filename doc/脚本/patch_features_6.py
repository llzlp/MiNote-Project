# -*- coding: utf-8 -*-
"""补丁 7：便签标签（设置/清除）+ 回收站恢复。"""
import io, os, sys

M = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project\src\app\src\main"
J = os.path.join(M, "java", "net", "micode", "notes")


def patch(path, pairs):
    with io.open(path, encoding="utf-8") as f:
        s = f.read()
    for old, new in pairs:
        if s.count(old) != 1:
            print("!! 锚点异常:", os.path.basename(path), repr(old[:45]))
            sys.exit(1)
        s = s.replace(old, new)
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok:", os.path.basename(path))


# 1) 表结构常量
patch(os.path.join(J, "data", "Notes.java"), [(
    '        public static final String PINNED = "pinned";',
    '        public static final String PINNED = "pinned";\n'
    '\n'
    '        /**\n'
    '         * 便签标签，空串表示未打标签\n'
    '         * <P> Type : TEXT </P>\n'
    '         */\n'
    '        public static final String TAG = "tag";'
)])

# 2) 数据库 v6
patch(os.path.join(J, "data", "NotesDatabaseHelper.java"), [
    ("private static final int DB_VERSION = 5;", "private static final int DB_VERSION = 6;"),
    ('            NoteColumns.PINNED + " INTEGER NOT NULL DEFAULT 0" +',
     '            NoteColumns.PINNED + " INTEGER NOT NULL DEFAULT 0," +\n'
     '            NoteColumns.TAG + " TEXT NOT NULL DEFAULT \'\'" +'),
    ("        if (oldVersion == 4) {\n            upgradeToV5(db);\n            oldVersion++;\n        }",
     "        if (oldVersion == 4) {\n            upgradeToV5(db);\n            oldVersion++;\n        }\n"
     "\n        if (oldVersion == 5) {\n            upgradeToV6(db);\n            oldVersion++;\n        }"),
    ('    private void upgradeToV5(SQLiteDatabase db) {\n'
     '        db.execSQL("ALTER TABLE " + TABLE.NOTE + " ADD COLUMN " + NoteColumns.PINNED\n'
     '                + " INTEGER NOT NULL DEFAULT 0");\n'
     '    }',
     '    private void upgradeToV5(SQLiteDatabase db) {\n'
     '        db.execSQL("ALTER TABLE " + TABLE.NOTE + " ADD COLUMN " + NoteColumns.PINNED\n'
     '                + " INTEGER NOT NULL DEFAULT 0");\n'
     '    }\n'
     '\n'
     '    /**\n'
     '     * v6：为便签表增加标签列，并建立标签索引。\n'
     '     *\n'
     '     * 标签用 TEXT 存单个标签而不是建关联表：本项目一个便签只打一个标签，\n'
     '     * 建多对多表属于过度设计，反而增加联表查询成本。\n'
     '     */\n'
     '    private void upgradeToV6(SQLiteDatabase db) {\n'
     '        db.execSQL("ALTER TABLE " + TABLE.NOTE + " ADD COLUMN " + NoteColumns.TAG\n'
     '                + " TEXT NOT NULL DEFAULT \'\'");\n'
     '        db.execSQL("CREATE INDEX IF NOT EXISTS note_tag_index ON " + TABLE.NOTE\n'
     '                + "(" + NoteColumns.TAG + ")");\n'
     '    }'),
])

# 3) 菜单项
patch(os.path.join(M, "res", "menu", "note_edit.xml"), [(
    '    <item\n        android:id="@+id/menu_note_info"\n        android:title="@string/menu_note_info" />',
    '    <item\n        android:id="@+id/menu_note_info"\n        android:title="@string/menu_note_info" />\n'
    '\n'
    '    <item\n        android:id="@+id/menu_set_tag"\n        android:title="@string/menu_set_tag" />\n'
    '\n'
    '    <item\n        android:id="@+id/menu_clear_tag"\n        android:title="@string/menu_clear_tag" />\n'
    '\n'
    '    <item\n        android:id="@+id/menu_restore"\n        android:title="@string/menu_restore" />'
)])

TAG_METHODS = '''
    private static final String[] TAG_PROJECTION = new String[] {
            Notes.NoteColumns.TAG
    };

    private static final String[] ORIGIN_PROJECTION = new String[] {
            Notes.NoteColumns.ORIGIN_PARENT_ID
    };

    /**
     * 弹出设置标签的对话框，输入框预填当前标签，便于在原标签上修改。
     */
    private void setTag() {
        final EditText input = new EditText(this);
        input.setSingleLine(true);
        input.setHint(R.string.tag_hint);
        String current = queryTag();
        if (current != null) {
            input.setText(current);
            input.setSelection(current.length());
        }
        new AlertDialog.Builder(this)
                .setTitle(R.string.menu_set_tag)
                .setView(input)
                .setPositiveButton(android.R.string.ok, new DialogInterface.OnClickListener() {
                    public void onClick(DialogInterface dialog, int which) {
                        saveTag(input.getText().toString());
                    }
                })
                .setNegativeButton(android.R.string.cancel, null)
                .show();
    }

    /**
     * 清除标签：与设置标签共用写入逻辑，传空串即清除。
     */
    private void clearTag() {
        saveTag("");
    }

    /**
     * 写入标签并给出提示。
     *
     * 这里做了三件轻量的规范化：去掉首尾空白、剥掉用户自己输入的 # 前缀、
     * 截断到 12 个字符。规范化的理由是标签要显示在列表与信息框里，
     * 过长会挤掉正文摘要，重复的 # 则会让显示出现“##标签”。
     */
    private void saveTag(String tag) {
        if (mWorkingNote == null || mWorkingNote.getNoteId() <= 0) {
            return;
        }
        String normalized = (tag == null) ? "" : tag.trim();
        if (normalized.startsWith("#")) {
            normalized = normalized.substring(1).trim();
        }
        if (normalized.length() > 12) {
            normalized = normalized.substring(0, 12);
        }
        ContentValues values = new ContentValues();
        values.put(Notes.NoteColumns.TAG, normalized);
        getContentResolver().update(
                ContentUris.withAppendedId(Notes.CONTENT_NOTE_URI, mWorkingNote.getNoteId()),
                values, null, null);
        Toast.makeText(this, normalized.length() == 0 ? getString(R.string.tag_cleared)
                : getString(R.string.tag_saved, normalized), Toast.LENGTH_SHORT).show();
    }

    /**
     * 读取当前便签的标签，只投影一列。
     */
    private String queryTag() {
        if (mWorkingNote == null || mWorkingNote.getNoteId() <= 0) {
            return null;
        }
        Cursor cursor = null;
        try {
            cursor = getContentResolver().query(
                    ContentUris.withAppendedId(Notes.CONTENT_NOTE_URI, mWorkingNote.getNoteId()),
                    TAG_PROJECTION, null, null, null);
            if (cursor != null && cursor.moveToFirst()) {
                return cursor.getString(0);
            }
        } finally {
            if (cursor != null) {
                cursor.close();
            }
        }
        return null;
    }

    /**
     * 把回收站中的便签恢复到它被删除前所在的文件夹。
     *
     * 恢复依据是 origin_parent_id：便签移入回收站时原文件夹会被记录在这里，
     * 因此不需要用户再选一次目标文件夹；如果该字段缺失（历史数据），
     * 退化为恢复到根目录，保证一定能恢复而不是失败。
     */
    private void restoreFromTrash() {
        if (mWorkingNote == null || mWorkingNote.getNoteId() <= 0) {
            return;
        }
        long originParentId = 0;
        Cursor cursor = null;
        try {
            cursor = getContentResolver().query(
                    ContentUris.withAppendedId(Notes.CONTENT_NOTE_URI, mWorkingNote.getNoteId()),
                    ORIGIN_PROJECTION, null, null, null);
            if (cursor != null && cursor.moveToFirst()) {
                originParentId = cursor.getLong(0);
            }
        } finally {
            if (cursor != null) {
                cursor.close();
            }
        }
        if (originParentId <= 0) {
            originParentId = Notes.ID_ROOT_FOLDER;
        }
        ContentValues values = new ContentValues();
        values.put(Notes.NoteColumns.PARENT_ID, originParentId);
        getContentResolver().update(
                ContentUris.withAppendedId(Notes.CONTENT_NOTE_URI, mWorkingNote.getNoteId()),
                values, null, null);
        Toast.makeText(this, R.string.restore_success, Toast.LENGTH_SHORT).show();
        finish();
    }
'''

act = os.path.join(J, "ui", "NoteEditActivity.java")
patch(act, [
    ("        } else if (itemId == R.id.menu_note_info) {\n            showNoteInfo();",
     "        } else if (itemId == R.id.menu_note_info) {\n            showNoteInfo();\n"
     "        } else if (itemId == R.id.menu_set_tag) {\n            setTag();\n"
     "        } else if (itemId == R.id.menu_clear_tag) {\n            clearTag();\n"
     "        } else if (itemId == R.id.menu_restore) {\n            restoreFromTrash();"),
    ("        MenuItem pinItem = menu.findItem(R.id.menu_pin);",
     "        // 回收站里的便签只提供“恢复”，置顶与标签对它没有意义\n"
     "        boolean inTrash = mWorkingNote.getFolderId() == Notes.ID_TRASH_FOLER;\n"
     "        MenuItem restoreItem = menu.findItem(R.id.menu_restore);\n"
     "        if (restoreItem != null) {\n"
     "            restoreItem.setVisible(inTrash);\n"
     "        }\n"
     "        MenuItem tagItem = menu.findItem(R.id.menu_set_tag);\n"
     "        if (tagItem != null) {\n"
     "            tagItem.setVisible(!inTrash);\n"
     "        }\n"
     "        MenuItem pinItem = menu.findItem(R.id.menu_pin);"),
])

with io.open(act, encoding="utf-8") as f:
    s = f.read().rstrip()
s = s[:-1].rstrip("\n") + "\n" + TAG_METHODS + "}\n"
with io.open(act, "w", encoding="utf-8", newline="\n") as f:
    f.write(s)
print("ok: NoteEditActivity 标签与恢复")

strs = os.path.join(M, "res", "values", "strings.xml")
with io.open(strs, encoding="utf-8") as f:
    s = f.read()
if "menu_set_tag" not in s:
    s = s.replace("</resources>",
                  '    <string name="menu_set_tag">设置标签</string>\n'
                  '    <string name="menu_clear_tag">清除标签</string>\n'
                  '    <string name="menu_restore">恢复到原文件夹</string>\n'
                  '    <string name="tag_hint">输入标签，例如：工作</string>\n'
                  '    <string name="tag_saved">已添加标签 #%1$s</string>\n'
                  '    <string name="tag_cleared">已清除标签</string>\n'
                  '    <string name="restore_success">已恢复到原文件夹</string>\n'
                  "</resources>")
    with io.open(strs, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok: strings.xml")
print("done")
