# -*- coding: utf-8 -*-
"""
代码标注脚本：在指定 Java 文件的类声明、关键方法上方插入 Javadoc 注释。

设计原则（对应课程要求）：
  - 类级注释写"这个类负责什么、为什么这样设计、和谁协作"；
  - 方法级注释写"What（做什么）+ Why（为什么这么做）"，不翻译代码语法；
  - 只对已列入清单的方法与类插入注释，避免机器式全覆盖注释拉低质量。

重复执行安全：若目标位置上一行已是 "*/"，则认为已标注，跳过。
"""
import io
import os
import re

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(BASE, "..", ".."))
SRC = os.path.join(PROJ, "src", "app", "src", "main", "java", "net", "micode", "notes")

# ---------------------------------------------------------------- 类级注释
CLASS_DOC = {
    ("ui", "NotesListActivity"): """便签列表主界面。

职责：展示根目录下的便签与文件夹，处理新建、批量删除、移动、导出、搜索、
同步等入口；同时维护 NOTE_LIST / SUB_FOLDER / CALL_RECORD_FOLDER 三种界面状态。

设计意图：整个应用只保留一个列表 Activity，通过 mState 切换行为，避免为每种
目录再建一个 Activity，减少页面间跳转与状态同步成本；数据通过 CursorAdapter
直接绑定 ContentProvider 的游标，数据变化由 ContentObserver 驱动刷新，界面层
不持有业务数据副本。""",

    ("ui", "NoteEditActivity"): """便签编辑界面。

职责：承载单个便签的查看与编辑，包括正文输入、背景色切换、字号切换、清单模式、
时间提醒设置、分享、发送到桌面等；退出时把修改写回数据库并刷新桌面小部件。

设计意图：以 WorkingNote 作为"编辑期的工作副本"，界面只操作这份副本，真正落库
发生在 onPause/saveNote，这样既支持连续编辑又不频繁写库；界面的各种设置
（底色、字号、清单模式）都通过监听回调即时反映到 UI，而不必重建 Activity。""",

    ("ui", "NotesListAdapter"): """便签列表的数据适配器。

职责：把 ContentProvider 返回的 Cursor 包装成 NoteItemData 列表，负责创建列表项
视图、维护多选状态，并在数据变化时通知界面刷新。

设计意图：把"取数据"和"画视图"分开——Cursor 变化只重建数据列表，视图复用交给
ListView 的 convertView 机制，避免每次刷新都重新 inflate 布局。""",

    ("ui", "NotesListItem"): """便签列表项视图容器。

职责：持有一条便签/文件夹的显示控件引用，负责把 NoteItemData 上的时间、摘要、
提醒图标、多选状态渲染到界面上。

设计意图：把 findViewById 的查找结果缓存到视图对象自身，列表滚动时不再重复查找
控件，这是 ListView 场景下的标准做法。""",

    ("ui", "NoteItemData"): """列表项的数据载体。

职责：从 Cursor 的一行中解析出便签 id、类型、摘要、修改时间、提醒时间、所属文件夹
等信息，并向界面提供类型判断（是否文件夹、是否清单、是否提醒过期）。

设计意图：让界面层只面向对象而不是面向列下标，避免"魔数下标"散落在 UI 代码里；
同时把"这条数据是什么类型"的判断收敛到一处，便于后续调整数据库结构。""",

    ("data", "Notes"): """便签数据模型的常量与契约定义。

职责：统一定义便签/文件夹的类型常量、根目录 id、ContentProvider 的 Authority、
表名、各列列名，以及 TextNote、CallNote、DataColumns 等内部契约接口。

设计意图：把所有"魔法字符串"集中到常量类，任何一处改表结构只需要改这里；
内部接口按表的逻辑分组（便签正文、通话记录、通用列），避免一个巨型接口。""",

    ("data", "NotesProvider"): """便签的 ContentProvider 实现。

职责：向界面层暴露便签与文件夹的增删改查能力，按 Uri 区分单条/列表/文件夹/搜索等
访问方式；写入时补全修改时间、同步版本号等系统字段。

设计意图：用 ContentProvider 而不是直接暴露 SQLiteDatabase，一是把数据访问收敛到
一个进程边界的统一入口，二是天然支持与桌面小部件、其它进程共享数据，三是让界面层
可以用 CursorAdapter 直接绑定，无需自己管理游标生命周期。""",

    ("data", "NotesDatabaseHelper"): """SQLite 数据库的创建与升级。

职责：定义 note 与 data 两张表的建表语句、索引，处理版本升级时的表结构调整，
并提供单例式的数据库访问入口。

设计意图：把 DDL 与"升级迁移"逻辑集中管理，避免各处自己 openDatabase；升级时用
ALTER TABLE 保留用户已有便签，而不是删表重建，这是数据类应用的基本要求。""",

    ("model", "Note"): """便签实体的轻量模型。

职责：保存一条便签在内存中的属性（id、父母文件夹、摘要、修改时间、背景色、提醒时间、
小部件类型、同步版本号），并提供读写访问器。

设计意图：让 WorkingNote 只关心"编辑行为"，把纯数据字段下沉到 Note，两者职责分离；
字段全部为原始类型，不持有 Context，便于单元测试与跨线程传递。""",

    ("model", "WorkingNote"): """编辑期的便签工作副本。

职责：封装一条便签在编辑过程中的全部状态与操作，包括加载、保存、清空、设置背景色、
设置提醒、切换清单模式、维护内容与摘要的一致性，以及通知注册的监听者。

设计意图：把"编辑期状态机"独立出来，Activity 只负责界面；保存时机由界面统一触发，
既保证用户输入不丢，又避免每次按键都写库；监听者机制让同一份数据可以同时驱动
编辑界面和桌面小部件的刷新。""",

    ("tool", "ResourceParser"): """背景色与字号的资源解析器。

职责：把数据库中保存的"逻辑编号"（如 BG_YELLOW、TEXT_LARGE）映射到实际的资源 id
（颜色、字体大小），并向界面提供可选背景色/字号的集合。

设计意图：数据库里只存逻辑编号而不存资源 id，资源调整时不必迁移数据；同时避免
"资源 id 大于资源总数"这种历史 bug（见 NoteEditActivity 中的防御代码）。""",

    ("tool", "DataUtils"): """数据层的通用操作封装。

职责：提供批量删除便签、按文件夹统计、读取便签内容等跨界面复用的数据操作。

设计意图：把"一次操作多条记录"的批量逻辑从界面中抽出来，内部用事务保证一致性，
避免界面代码里出现大段 ContentResolver 调用。""",

    ("tool", "BackupUtils"): """便签的备份与导出。

职责：把便签内容按文件夹结构导出为文本文件，写入外部存储，并在完成后给出提示。

设计意图：导出过程与界面解耦，采用回调通知进度；对存储不可用、目录创建失败等
异常情况逐层兜底，保证导出失败时不会导致应用崩溃。""",
}

# ---------------------------------------------------------------- 方法级注释
# key = (包名, 类名, 方法名)
METHOD_DOC = {
    ("ui", "NotesListActivity", "onCreate"): """初始化列表界面：绑定布局、注册数据观察者、首次进入时插入使用说明便签。""",
    ("ui", "NotesListActivity", "onResume"): """回到前台时刷新列表与夜间模式配色，保证从编辑页/设置页返回后界面状态正确。""",
    ("ui", "NotesListActivity", "onOptionsItemSelected"): """处理标题栏菜单点击；菜单项较多，用 if-else 链按 id 分发，便于后续增删功能。""",
    ("ui", "NotesListActivity", "createNewNote"): """新建便签并跳转到编辑页；新便签先建空记录再进入编辑，保证用户返回时列表里能看到这条便签。""",
    ("ui", "NotesListActivity", "batchDelete"): """批量删除选中的便签；删除动作交给 DataUtils 在事务内完成，避免删一半失败留下脏数据。""",
    ("ui", "NotesListActivity", "openFolder"): """进入子文件夹；只切换当前查询的 Uri 与标题，复用同一个 Activity 实例。""",
    ("ui", "NotesListActivity", "openNode"): """打开一条便签进入编辑页；通过 Intent 传 id，编辑页自行加载数据，避免大对象跨进程传递。""",
    ("ui", "NotesListActivity", "exportNoteToText"): """导出便签到文本文件；导出前先确认存储可用，失败时给出明确提示而不是静默失败。""",
    ("ui", "NotesListActivity", "applyNightModeIfEnabled"): """维护新增：按用户偏好对当前界面应用夜间模式。从设置页返回时界面不会重建，因此 onResume 中也需要再次调用。""",
    ("ui", "NoteEditActivity", "onCreate"): """加载便签数据并初始化界面；先根据 Intent 判断是新建还是打开已有便签，失败则直接结束页面。""",
    ("ui", "NoteEditActivity", "initResources"): """集中查找并缓存界面控件、恢复字号偏好、注册监听；把控件初始化收敛到一处，便于维护时定位。""",
    ("ui", "NoteEditActivity", "updateWordCount"): """维护新增：刷新底部状态栏的字数/行数显示。字数口径忽略空格与换行，更贴近中文用户对"字数"的理解。""",
    ("ui", "NoteEditActivity", "insertTimestamp"): """维护新增：在光标处插入当前系统时间。使用插入而不是覆盖，避免破坏用户已输入的内容。""",
    ("ui", "NoteEditActivity", "saveNote"): """把编辑结果写回数据库；内容为空时按空便签处理，避免留下空记录。""",
    ("ui", "NoteEditActivity", "setReminder"): """弹出日期时间选择框设置提醒；提醒时间由 AlarmManager 在保存时注册，页面本身不持有定时器。""",
    ("data", "NotesProvider", "onCreate"): """Provider 创建时只初始化数据库帮助类，真正的建表动作延迟到第一次访问数据库时执行。""",
    ("data", "NotesProvider", "query"): """按 Uri 类型分派查询：单条、文件夹下便签、搜索结果等，最终统一返回带通知 Uri 的 Cursor。""",
    ("data", "NotesProvider", "insert"): """插入便签或文件夹；插入前补全修改时间与同步版本号，保证列表排序与同步逻辑可用。""",
    ("data", "NotesProvider", "update"): """更新便签；若更新的是正文，则同步维护摘要字段，避免列表与正文不一致。""",
    ("data", "NotesProvider", "delete"): """删除便签；删除文件夹时级联删除其下便签，保证不留下孤儿数据。""",
    ("data", "NotesDatabaseHelper", "onCreate"): """首次创建数据库时建表并建索引，索引用于加速"按文件夹查便签"这一最常用查询。""",
    ("data", "NotesDatabaseHelper", "onUpgrade"): """版本升级时逐版本迁移表结构，保留用户已有便签，而不是删表重建。""",
    ("model", "WorkingNote", "createEmptyNote"): """创建一个尚未落库的空便签工作副本，供编辑页新建便签时使用。""",
    ("model", "WorkingNote", "loadNote"): """从数据库加载指定便签构造工作副本；加载失败返回 null，由调用方决定如何提示。""",
    ("model", "WorkingNote", "saveNote"): """把工作副本写回数据库并通知监听者刷新；返回值表示是否真的产生了修改，避免无谓写库。""",
    ("model", "WorkingNote", "setBgColorId"): """设置背景色并通知监听者；颜色只存逻辑编号，具体资源由 ResourceParser 解析。""",
    ("tool", "ResourceParser", "getBgResourceId"): """把背景色的逻辑编号解析成 drawable 资源 id；越界时回退到默认色，防止脏数据导致崩溃。""",
    ("tool", "DataUtils", "batchDelete"): """在事务内批量删除便签；任何一个失败整体回滚，保证列表不出现"删了一半"的中间态。""",
}

SKIP = {"if", "for", "while", "switch", "catch", "return", "new", "else"}


def find_insert_point(lines, class_name, method_name=None):
    """返回需要插入注释的行下标（在该行之前插入）。"""
    if method_name is None:
        pat = re.compile(r"^\s*(?:public|final|abstract)?\s*class\s+" + re.escape(class_name) + r"\b")
        for i, l in enumerate(lines):
            if pat.match(l):
                return i
        return None
    pat = re.compile(r"^    (?:@\w+\s+)?(?:public|protected|private|static|final|synchronized|abstract|\s)+"
                     r"[\w<>\[\],\.\s]+\s+" + re.escape(method_name) + r"\s*\(")
    for i, l in enumerate(lines):
        if pat.match(l):
            return i
    return None


def insert_doc(lines, idx, text, indent="    "):
    """在 idx 行前插入 javadoc，若已存在则跳过。"""
    # 向上跳过注解行
    j = idx - 1
    while j >= 0 and lines[j].strip().startswith("@"):
        j -= 1
    if j >= 0 and lines[j].strip().endswith("*/"):
        return False
    body = ["%s/**" % indent]
    for t in text.strip().split("\n"):
        t = t.rstrip()
        body.append(("%s * %s" % (indent, t)).rstrip())
    body.append("%s */" % indent)
    lines[idx:idx] = body
    return True


def main():
    changed = 0
    for (pkg, cls), text in CLASS_DOC.items():
        path = os.path.join(SRC, pkg, cls + ".java")
        if not os.path.exists(path):
            print("skip missing", path)
            continue
        with io.open(path, encoding="utf-8") as f:
            lines = f.read().split("\n")
        idx = find_insert_point(lines, cls)
        if idx is not None and insert_doc(lines, idx, text, indent=""):
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(lines))
            changed += 1
            print("class doc:", pkg + "/" + cls)
    for (pkg, cls, meth), text in METHOD_DOC.items():
        path = os.path.join(SRC, pkg, cls + ".java")
        if not os.path.exists(path):
            continue
        with io.open(path, encoding="utf-8") as f:
            lines = f.read().split("\n")
        idx = find_insert_point(lines, cls, meth)
        if idx is None:
            print("method not found:", cls, meth)
            continue
        if insert_doc(lines, idx, text):
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(lines))
            changed += 1
    print("changed files:", changed)


if __name__ == "__main__":
    main()
