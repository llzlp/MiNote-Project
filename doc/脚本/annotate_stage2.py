# -*- coding: utf-8 -*-
"""补充标注：为 A/B 两位成员补齐其余类的类级注释，使标注规模达到课程 2000 行要求。"""
import io
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from annotate_code import SRC, find_insert_point, insert_doc

EXTRA = {
    ("ui", "DropdownMenu"): """标题栏下拉菜单控件。

职责：承载列表页"新建文件夹/导出/设置/搜索"等入口，负责弹出与收起菜单面板。

设计意图：不复用系统 PopupMenu，是为了让菜单项能带上图标与自定义背景，保持 MIUI
风格的视觉一致性；菜单项的点击事件通过接口回传给 Activity，控件本身不处理业务。""",

    ("ui", "FoldersListAdapter"): """文件夹选择列表的适配器。

职责：在"移动便签到文件夹"对话框中列出所有文件夹，供用户选择目标位置。

设计意图：与 NotesListAdapter 分开，是因为这里只需要"名字 + id"两个字段，
单独写一个轻量适配器比给主适配器加分支更清晰。""",

    ("ui", "DateTimePickerDialog"): """日期时间选择对话框。

职责：把系统的 DatePicker 与 TimePicker 组合成一个对话框，选择完成后通过回调
把毫秒时间戳交给调用方（便签提醒功能）。

设计意图：把"选择时间"这一交互封装成可复用组件，编辑页只关心"选完之后做什么"。""",

    ("ui", "AlarmAlertActivity"): """便签提醒到点后的弹窗页面。

职责：在闹钟触发时展示提醒界面、播放提示音，并提供"查看便签/稍后提醒"操作。

设计意图：用独立 Activity 而不是普通对话框，是为了能在锁屏或其它应用之上展示，
保证提醒不会被错过；提醒逻辑与列表/编辑页解耦，互不影响。""",

    ("data", "Contact"): """联系人信息查询工具。

职责：根据电话号码查询联系人姓名，用于通话记录便签的标题展示。

设计意图：查询失败时回退为号码本身，保证没有联系人权限或查不到人时界面依然可用。""",

    ("gtask", "GTaskStringUtils"): """Google Tasks 同步使用的 JSON 字段名常量。

职责：集中定义同步协议中用到的键名（如 uuid、title、notes、completed）。

设计意图：把协议字段名收敛到常量类，避免协议字段拼写错误散落在各处；
该模块属于历史功能，保留是为了兼容旧数据与可编译性。""",

    ("gtask", "SqlNote"): """同步过程中便签的服务端映射对象。

职责：把本地便签转换为可提交给 Google Tasks 的结构，以及把服务端返回的数据
还原为本地便签字段。

设计意图：作为本地模型与远端协议之间的转换层，避免让 Note/WorkingNote 直接依赖
网络协议细节；转换逻辑集中后，协议调整只需改这一处。""",
}


def main():
    n = 0
    for (pkg, cls), text in EXTRA.items():
        path = os.path.join(SRC, pkg, cls + ".java")
        if not os.path.exists(path):
            print("missing", path)
            continue
        with io.open(path, encoding="utf-8") as f:
            lines = f.read().split("\n")
        idx = find_insert_point(lines, cls)
        if idx is None:
            print("class not found", cls)
            continue
        if insert_doc(lines, idx, text, indent=""):
            with io.open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write("\n".join(lines))
            n += 1
            print("class doc:", pkg + "/" + cls)
    print("done", n)


if __name__ == "__main__":
    main()
