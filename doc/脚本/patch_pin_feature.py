# -*- coding: utf-8 -*-
"""补丁：新增“便签置顶”维护功能（表结构 + 排序 + 编辑页菜单）。"""
import io, os, sys

ROOT = r"C:\Users\刘旺\Doubao\chats\2026-12-06\new-chat\MiNote-Project\src\app\src\main"
J = os.path.join(ROOT, "java", "net", "micode", "notes")
R = os.path.join(ROOT, "res")


def patch(path, pairs, add_imports=()):
    with io.open(path, encoding="utf-8") as f:
        s = f.read()
    orig = s
    for old, new in pairs:
        n = s.count(old)
        if n != 1:
            print("!! 匹配 %d 次，失败：%s | %r" % (n, os.path.basename(path), old[:60]))
            sys.exit(1)
        s = s.replace(old, new)
    for imp in add_imports:
        line = "import %s;\n" % imp
        if line in s:
            continue
        anchor = s.index("import ")
        # 插到第一个 import 之前，保持编译期无副作用
        s = s[:anchor] + line + s[anchor:]
    with io.open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(s)
    print("ok:", os.path.basename(path), len(orig), "->", len(s))


# 1) 表结构常量
patch(os.path.join(J, "data", "Notes.java"), [(
    '        public static final String VERSION = "version";',
    '        public static final String VERSION = "version";\n'
    '\n'
    '        /**\n'
    '         * 置顶标记，0 表示普通便签，1 表示置顶便签\n'
    '         * <P> Type : INTEGER (0/1) </P>\n'
    '         */\n'
    '        public static final String PINNED = "pinned";'
)])

# 2) 数据库版本 + 建表 SQL + 升级路径
patch(os.path.join(J, "data", "NotesDatabaseHelper.java"), [
    ("private static final int DB_VERSION = 4;", "private static final int DB_VERSION = 5;"),
    ('            NoteColumns.VERSION + " INTEGER NOT NULL DEFAULT 0" +',
     '            NoteColumns.VERSION + " INTEGER NOT NULL DEFAULT 0," +\n'
     '            NoteColumns.PINNED + " INTEGER NOT NULL DEFAULT 0" +'),
    ("        if (oldVersion == 3) {\n            upgradeToV4(db);\n            oldVersion++;\n        }",
     "        if (oldVersion == 3) {\n            upgradeToV4(db);\n            oldVersion++;\n        }\n"
     "\n        if (oldVersion == 4) {\n            upgradeToV5(db);\n            oldVersion++;\n        }"),
    ('    private void upgradeToV4(SQLiteDatabase db) {\n'
     '        db.execSQL("ALTER TABLE " + TABLE.NOTE + " ADD COLUMN " + NoteColumns.VERSION\n'
     '                + " INTEGER NOT NULL DEFAULT 0");\n'
     '    }',
     '    private void upgradeToV4(SQLiteDatabase db) {\n'
     '        db.execSQL("ALTER TABLE " + TABLE.NOTE + " ADD COLUMN " + NoteColumns.VERSION\n'
     '                + " INTEGER NOT NULL DEFAULT 0");\n'
     '    }\n'
     '\n'
     '    /**\n'
     '     * v5：为便签表增加置顶标记。\n'
     '     *\n'
     '     * 用 ALTER TABLE 而不是重建表，保证用户已存的便签不丢；\n'
     '     * 老数据通过 DEFAULT 0 自动视为未置顶，不需要额外的 UPDATE 语句。\n'
     '     */\n'
     '    private void upgradeToV5(SQLiteDatabase db) {\n'
     '        db.execSQL("ALTER TABLE " + TABLE.NOTE + " ADD COLUMN " + NoteColumns.PINNED\n'
     '                + " INTEGER NOT NULL DEFAULT 0");\n'
     '    }'),
])

# 3) 列表排序：置顶优先
patch(os.path.join(J, "ui", "NotesListActivity.java"), [(
    '                }, NoteColumns.TYPE + " DESC," + NoteColumns.MODIFIED_DATE + " DESC");',
    '                }, NoteColumns.PINNED + " DESC," + NoteColumns.TYPE + " DESC,"\n'
    '                        + NoteColumns.MODIFIED_DATE + " DESC");'
)])

# 4) 编辑页：菜单项 + 处理逻辑
patch(os.path.join(J, "ui", "NoteEditActivity.java"), [
    ("    private TextView mWordCount;",
     "    private TextView mWordCount;\n"
     "\n"
     "    /**\n"
     "     * 当前便签的置顶状态。\n"
     "     *\n"
     "     * 置顶只影响列表排序、不影响正文，因此不需要经过 WorkingNote 的保存流程；\n"
     "     * 打开菜单时读一次库，切换后同步更新内存值，避免菜单标题与数据库不一致。\n"
     "     */\n"
     "    private boolean mPinned;"),
    ("        if (mWorkingNote.hasClockAlert()) {\n"
     "            menu.findItem(R.id.menu_alert).setVisible(false);\n"
     "        } else {\n"
     "            menu.findItem(R.id.menu_delete_remind).setVisible(false);\n"
     "        }\n"
     "        return true;",
     "        if (mWorkingNote.hasClockAlert()) {\n"
     "            menu.findItem(R.id.menu_alert).setVisible(false);\n"
     "        } else {\n"
     "            menu.findItem(R.id.menu_delete_remind).setVisible(false);\n"
     "        }\n"
     "        // 通话记录类型的便签没有置顶项，findItem 可能为空，必须先判空\n"
     "        MenuItem pinItem = menu.findItem(R.id.menu_pin);\n"
     "        if (pinItem != null) {\n"
     "            refreshPinnedState();\n"
     "            pinItem.setTitle(mPinned ? R.string.menu_unpin : R.string.menu_pin);\n"
     "        }\n"
     "        return true;"),
    ("        } else if (itemId == R.id.menu_delete_remind) {",
     "        } else if (itemId == R.id.menu_pin) {\n"
     "            togglePin();\n"
     "        } else if (itemId == R.id.menu_delete_remind) {"),
])

# 5) 菜单 XML
patch(os.path.join(R, "menu", "note_edit.xml"), [(
    '    <item\n        android:id="@+id/menu_alert"\n        android:title="@string/menu_alert" />',
    '    <item\n        android:id="@+id/menu_alert"\n        android:title="@string/menu_alert" />\n'
    '\n'
    '    <item\n        android:id="@+id/menu_pin"\n        android:title="@string/menu_pin" />'
)])
print("done")
