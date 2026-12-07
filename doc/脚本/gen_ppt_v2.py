# -*- coding: utf-8 -*-
"""生成汇报 PPT v2（16:9，按 15 项维护 + Lint 治理重排）。"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

BASE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(BASE, "..", ".."))
DOC = os.path.join(PROJ, "doc")
UML = os.path.join(DOC, "UML源文件")
SHOT = os.path.join(DOC, "运行截图")
OUT = os.path.join(DOC, "汇报PPT", "MiNote开源软件阅读与维护汇报.pptx")

FONT = "微软雅黑"
DARK = RGBColor(0x22, 0x22, 0x22)
BLUE = RGBColor(0x1F, 0x4E, 0x79)
GREY = RGBColor(0x66, 0x66, 0x66)
LIGHT = RGBColor(0xF2, 0xF5, 0xF9)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def slide():
    return prs.slides.add_slide(BLANK)


def text(s, x, y, w, h, lines, size=18, bold=False, color=DARK, align=PP_ALIGN.LEFT):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(6)
        r = p.add_run()
        r.text = line
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.name = FONT
        r.font.color.rgb = color
    return tb


def title(s, t, sub=None):
    bar = s.shapes.add_shape(1, Inches(0.6), Inches(0.55), Inches(0.12), Inches(0.6))
    bar.fill.solid()
    bar.fill.fore_color.rgb = BLUE
    bar.line.fill.background()
    text(s, 0.85, 0.5, 11.6, 0.7, [t], size=28, bold=True, color=BLUE)
    if sub:
        text(s, 0.85, 1.15, 11.9, 0.45, [sub], size=13, color=GREY)
    line = s.shapes.add_shape(1, Inches(0.6), Inches(1.62), Inches(12.1), Emu(12000))
    line.fill.solid()
    line.fill.fore_color.rgb = RGBColor(0xCC, 0xD5, 0xE0)
    line.line.fill.background()


def pic(s, path, x, y, h):
    if os.path.exists(path):
        s.shapes.add_picture(path, Inches(x), Inches(y), height=Inches(h))


def bullets(s, x, y, w, h, items, size=17):
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, (k, v) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(9)
        r = p.add_run()
        r.text = "▪ " + k
        r.font.size = Pt(size)
        r.font.bold = True
        r.font.name = FONT
        r.font.color.rgb = BLUE
        if v:
            r2 = p.add_run()
            r2.text = "：" + v
            r2.font.size = Pt(size)
            r2.font.name = FONT
            r2.font.color.rgb = DARK


def table(s, x, y, w, data, size=12, row_h=0.34):
    rows, cols = len(data), len(data[0])
    gt = s.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(row_h * rows)).table
    for i, row in enumerate(data):
        for j, v in enumerate(row):
            cell = gt.cell(i, j)
            cell.text = str(v)
            for p in cell.text_frame.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(size)
                    r.font.name = FONT
                    r.font.bold = (i == 0)
                    r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if i == 0 else DARK
            if i == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = BLUE
    return gt


# ---------------------------------------------------------------- 1 封面
s = slide()
band = s.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(2.9))
band.fill.solid()
band.fill.fore_color.rgb = BLUE
band.line.fill.background()
text(s, 0.9, 0.8, 11.5, 1.0, ["开源软件阅读、分析与维护"], size=40, bold=True,
     color=RGBColor(0xFF, 0xFF, 0xFF))
text(s, 0.9, 1.85, 11.5, 0.6, ["——以小米便签 MiNote（MiCode/Notes）为例"], size=20,
     color=RGBColor(0xDD, 0xE6, 0xF0))
text(s, 0.9, 3.6, 11.5, 1.8,
     ["软件工程综合实践一", "小组成员：刘旺（llzlp）、黄雅琪（Clara416768）",
      "Java / Android　约 1 万行　15 项维护　2026 年 12 月"], size=17, color=GREY)

# ---------------------------------------------------------------- 2 成果总览
s = slide()
title(s, "成果总览：四个阶段的硬指标达成情况")
table(s, 0.7, 1.85, 12.0, [
    ("阶段", "课程要求", "本组实际", "达成"),
    ("① 阅读（泛读）", "结对读完全部代码", "40 个文件 / 10299 行，完成泛读报告与 5 张 UML", "✔"),
    ("② 标注（精读）", "每人 ≥ 2000 行", "刘旺 9 类 2245 行、黄雅琪 11 类 2163 行", "✔"),
    ("③ 分析（质量）", "工具 + 人工分析", "Lint 扫描 + 自写度量脚本，报告 4 章齐全", "✔"),
    ("④ 维护", "≥ 2 项功能、新增 ≥ 1000 行", "15 项功能，累计新增 1038 行", "✔"),
    ("工程规范", "四分支 + src/doc 目录", "master/develop/a_branch/b_branch，97 次提交", "✔"),
], size=12, row_h=0.62)
text(s, 0.7, 6.15, 12.0, 0.8,
     ["补充成果：Lint 问题由 150 条整改至 85 条；APK 在 Pixel 5（Android 13）实机验证通过。"],
     size=13, color=GREY)

# ---------------------------------------------------------------- 3 分工
s = slide()
title(s, "一、任务分工与协作机制")
bullets(s, 0.8, 1.9, 6.0, 4.6, [
    ("刘旺（A）", "ui + widget 界面层，9 个类 2245 行"),
    ("黄雅琪（B）", "data + model + tool + gtask 数据层，11 个类 2163 行"),
    ("交叉评审", "互读对方标注的类，重点看“注释是否只是复述代码”"),
    ("提交署名", "GitHub 用户名提交，.mailmap 统一显示"),
], size=15)
table(s, 7.2, 2.0, 5.3, [
    ("维度", "数值"),
    ("提交总数", "97 次"),
    ("刘旺 / 黄雅琪", "49 / 48"),
    ("标注代码", "4408 行"),
    ("新增代码", "1038 行"),
    ("Lint 整改", "150 → 85 条"),
], size=13, row_h=0.5)

# ---------------------------------------------------------------- 4 用例图
s = slide()
title(s, "二、泛读：软件功能与用例", "从界面入口反推功能边界，梳理出 5 类用例")
pic(s, os.path.join(UML, "用例图.png"), 0.5, 1.85, 5.0)
bullets(s, 6.4, 1.95, 6.3, 4.6, [
    ("便签管理", "新建、编辑、删除、复制、移动、置顶、恢复"),
    ("组织方式", "文件夹、标签、清单（checklist）模式"),
    ("提醒与同步", "闹钟提醒、小米账号云同步、桌面小部件"),
    ("数据导出", "导出文本 / Markdown / HTML"),
    ("辅助功能", "搜索、夜间模式、字数统计"),
], size=14)

# ---------------------------------------------------------------- 5 包图
s = slide()
title(s, "三、泛读：软件架构（包图）", "五个包，职责清晰，但 ui 与 data 之间存在双向依赖")
pic(s, os.path.join(UML, "包图.png"), 0.5, 1.85, 4.9)
bullets(s, 6.4, 1.95, 6.3, 4.8, [
    ("ui", "Activity / Adapter / 自定义控件，约 5000 行，体量最大"),
    ("data", "Notes、NoteData、数据库帮助类与触发器"),
    ("gtask", "与小米服务端的同步协议（GTASK 任务队列）"),
    ("model", "Note、NoteData 等数据模型"),
    ("tool", "资源解析、备份、夜间模式等工具类"),
    ("发现的问题", "ui 直接读 data 的表结构，缺少 service 层隔离"),
], size=14)

# ---------------------------------------------------------------- 6 标注成果
s = slide()
title(s, "四、代码标注：分工与成果")
table(s, 0.8, 1.9, 7.0, [
    ("成员", "负责包", "类数", "标注代码行"),
    ("刘旺", "ui / widget", "9", "2245"),
    ("黄雅琪", "data / model / tool / gtask", "11", "2163"),
    ("合计", "—", "20", "4408"),
], size=14, row_h=0.55)
text(s, 0.8, 4.3, 7.0, 2.2,
     ["标注口径：统计“被标注类的代码行数”，不是注释行数。",
      "标注方式：先读代码 → 手写中文说明（职责 / 设计意图）→ 用 Python 脚本插入到类头，",
      "保证插入位置与缩进正确，且可重复执行不重复插入。"], size=13, color=GREY)

# ---------------------------------------------------------------- 7 注释写法
s = slide()
title(s, "四、代码标注：注释写法的取舍", "只标类头与关键方法，不做“每行都注释”")
text(s, 0.7, 1.85, 5.9, 0.5, ["✗ 不这样写（翻译代码）"], size=15, bold=True,
     color=RGBColor(0xC0, 0x39, 0x2B))
text(s, 0.7, 2.35, 5.9, 3.0,
     ["// 判断是否为空", "if (note == null) {", "    // 返回", "    return;", "}"],
     size=13)
text(s, 6.9, 1.85, 5.9, 0.5, ["✓ 这样写（说清职责与意图）"], size=15, bold=True,
     color=RGBColor(0x2E, 0x7D, 0x32))
text(s, 6.9, 2.35, 5.9, 3.4,
     ["/**",
      " * SQLite 数据库的创建与升级。",
      " * 职责：定义 note/data 两张表的建表语句与索引，处理版本升级，",
      " *       提供单例式访问入口。",
      " * 设计意图：把 DDL 与升级迁移集中管理，避免各处自行 openDatabase；",
      " *       升级时用 ALTER TABLE 保留用户数据。",
      " */"], size=11)
text(s, 0.7, 4.9, 12.0, 1.6,
     ["原则：类级注释回答“这个类为什么存在、和谁协作”；方法级注释写 What + Why；",
      "原有英文注释保留（它们已经说明了“做什么”），不重复翻译。"], size=13, color=GREY)

# ---------------------------------------------------------------- 8 度量
s = slide()
title(s, "五、质量分析：规模与结构度量", "工具：Android Lint + 自写 Python 度量脚本（SonarQube 因环境不可用，报告已说明）")
table(s, 0.8, 1.95, 6.2, [
    ("指标", "数值"),
    ("文件 / 总行 / 代码行", "40 / 10299 / 7524"),
    ("注释行 / 注释率", "1309 / 17.4%"),
    ("方法数", "471"),
    ("平均方法长度", "12.8 行"),
    ("平均圈复杂度", "3.14"),
    ("复杂度 > 10 的方法", "21 个"),
    ("超长方法（≥50 行）", "17 个"),
    ("重复代码块（6 行窗口）", "119 处"),
], size=13, row_h=0.46)
bullets(s, 7.3, 2.0, 5.4, 4.4, [
    ("结论一", "注释率 17.4% 处于合理区间，但集中在类头"),
    ("结论二", "圈复杂度整体健康，长尾集中在 gtask 同步与 ui 事件处理"),
    ("结论三", "重复块多为适配器样板代码，属可接受范围"),
], size=14)

# ---------------------------------------------------------------- 9 Lint 分布
s = slide()
title(s, "五、质量分析：Lint 主要问题分布", "初次扫描 150 条：Fatal 2 / Error 15 / Warning 133")
table(s, 0.8, 1.95, 6.4, [
    ("规则", "条数", "性质"),
    ("RtlHardcoded", "32", "国际化"),
    ("ContentDescription", "26", "无障碍"),
    ("TypographyEllipsis", "15", "文案规范"),
    ("MissingTranslation", "12", "国际化"),
    ("UnusedResources", "10", "冗余资源"),
    ("InflateParams", "6", "性能"),
    ("ApplySharedPref", "5", "性能"),
    ("StaticFieldLeak", "5", "内存泄漏"),
], size=13, row_h=0.44)
bullets(s, 7.5, 2.0, 5.2, 4.4, [
    ("最高优先级", "Fatal 级 2 条：PendingIntent 未声明可变性，Android 12+ 会直接崩溃"),
    ("批量项", "RTL 与无障碍类合计 58 条，属可机械整改"),
    ("需人工判断", "StaticFieldLeak / InflateParams 必须看调用上下文"),
], size=13)

# ---------------------------------------------------------------- 10 15 项功能
s = slide()
title(s, "六、软件维护：15 项功能全景", "1 项适应性维护 + 14 项完善性维护，累计新增 1038 行")
table(s, 0.6, 1.85, 12.1, [
    ("类别", "功能", "关键实现"),
    ("适应性", "构建体系迁移（Eclipse → Gradle + AGP 9）", "namespace、exported、通知渠道、R.id 常量替换"),
    ("编辑增强", "字数统计 / 字数超限提醒", "TextWatcher + 阈值变色（500 橙 / 1000 红），只提示不拦截"),
    ("编辑增强", "一键插入时间 / 插入日期", "insertTimestamp()、insertDate()，光标定位到串尾"),
    ("编辑增强", "便签信息对话框", "字数、行数、段落、字符数、阅读时长、置顶状态"),
    ("组织管理", "便签置顶（v5）", "pinned 列 + pinned DESC 排序 + 菜单动态切换"),
    ("组织管理", "便签标签（v6）", "tag 列 + 索引，写入前规范化（剥 #、截 12 字）"),
    ("组织管理", "回收站恢复", "按 origin_parent_id 回原位，文件夹缺失回根目录"),
    ("展示", "列表显示字数 / 复制便签", "列表项追加“· N 字”；先写 note 再写 data"),
    ("导出", "导出 Markdown / HTML", "BackupUtils：buildMarkdown()、escapeHtml()"),
    ("体验", "夜间模式 / 跟随系统", "NightModeHelper + SystemDarkModeUtils，手动优先"),
], size=11, row_h=0.44)

# ---------------------------------------------------------------- 11 原型截图
s = slide()
title(s, "六、软件维护：新增功能原型", "Pixel 5 / Android 13 实机运行验证")
pic(s, os.path.join(SHOT, "14-维护后编辑页.png"), 0.6, 1.9, 4.9)
pic(s, os.path.join(SHOT, "13-维护后列表页.png"), 4.4, 1.9, 4.9)
bullets(s, 8.2, 2.0, 4.6, 4.4, [
    ("编辑页", "底部状态栏：字数 37 · 行数 1 / 插入时间 / 导出 MD"),
    ("列表页", "置顶便签置顶显示，时间后带字数"),
    ("数据库", "user_version = 6，pinned 与 tag 迁移生效"),
], size=13)

# ---------------------------------------------------------------- 12 数据库
s = slide()
title(s, "六、软件维护：数据库两次迁移", "ALTER TABLE 保留老用户数据，onUpgrade 才走迁移路径")
table(s, 0.8, 1.95, 11.6, [
    ("版本", "变更", "迁移方法", "影响"),
    ("v5", "note 表新增 pinned INTEGER DEFAULT 0", "upgradeToV5()：ALTER TABLE", "列表排序改为置顶优先"),
    ("v6", "note 表新增 tag TEXT，并建索引 idx_note_tag", "upgradeToV6()：ALTER + CREATE INDEX", "标签按值查询不再全表扫描"),
], size=13, row_h=0.6)
bullets(s, 0.8, 3.9, 11.6, 3.0, [
    ("踩过的坑", "只测了新装用户的 onCreate 路径，老用户升级路径没跑到，手动把 user_version 降回 4 才验证出来"),
    ("规范要求", "表名统一 t_ 前缀的讨论未采纳——保持与原项目一致，优先减少改动面"),
], size=14)

# ---------------------------------------------------------------- 13 Lint 治理
s = slide()
title(s, "七、Lint 治理：150 条压到 85 条", "按“能不能验证”排序，而不是按告警条数排序")
table(s, 0.7, 1.9, 6.3, [
    ("已修复", "数量"),
    ("RtlHardcoded 改 start/end", "47 处"),
    ("内容描述 contentDescription", "5 个布局"),
    ("省略号 / 主线程写盘", "15 处 / 5 处"),
    ("PendingIntent 补 IMMUTABLE", "2 处"),
    ("未使用资源及其冗余翻译", "11 项 + 10 条"),
    ("多余减号、字符串拼接等", "20 余处"),
], size=12, row_h=0.46)
table(s, 7.3, 1.9, 5.4, [
    ("未修复", "原因"),
    ("MissingTranslation 42", "需补多语言译文"),
    ("UseCompoundDrawables 4", "需重排布局"),
    ("StaticFieldLeak 5", "涉及异步任务重构"),
], size=12, row_h=0.58)
text(s, 0.7, 5.45, 12.0, 1.4,
     ["一个意外发现：编辑页有一行 setVisibility(- View.VISIBLE)，多了一个减号——编译能过，",
      "但背景选择按钮在部分机型上不显示。这是原项目遗留的真实缺陷，泛读时定位出来并修掉。"],
     size=13, color=GREY)

# ---------------------------------------------------------------- 14 工程化踩坑
s = slide()
title(s, "八、工程化改造：踩过的坑")
table(s, 0.7, 1.85, 12.0, [
    ("坑", "现象", "解决方式"),
    ("中文路径", "Gradle 在含中文的路径下直接失败", "android.overridePathCheck=true"),
    ("AGP 8+ 强制要求", "manifest 缺 namespace / exported 无法打包", "补声明，暴露的都设 exported"),
    ("Notification API", "setLatestEventInfo 在 API 23+ 被移除", "改 NotificationCompat.Builder + 通知渠道"),
    ("R.id 非常量", "AGP 9 起 switch(R.id.x) 编译报错", "5 处 switch 改 if-else 链"),
    ("布局被挤", "ScrollView 内状态栏把按钮顶出屏幕", "EditText 改 0dip + weight=1"),
], size=12, row_h=0.62)

# ---------------------------------------------------------------- 15 Git
s = slide()
title(s, "九、Git 仓库与协作规范")
bullets(s, 0.8, 1.95, 6.2, 4.4, [
    ("分支模型", "master 只收 develop 合并；a_branch / b_branch 各自开发"),
    ("目录规范", "src 放源码工程，doc 放全部文档与脚本"),
    ("提交粒度", "一处改动一次提交，97 次提交无“期末一次性批量”"),
    ("署名规范", ".mailmap 统一显示真实 GitHub 账号"),
], size=14)
table(s, 7.3, 2.0, 5.3, [
    ("项", "数值"),
    ("提交总数", "97"),
    ("llzlp", "49"),
    ("Clara416768", "48"),
    ("分支", "4 个"),
], size=13, row_h=0.5)
text(s, 0.8, 5.6, 12.0, 0.8, ["仓库：https://github.com/llzlp/MiNote-Project"], size=13, color=GREY)

# ---------------------------------------------------------------- 16 收获
s = slide()
title(s, "十、收获与反思")
bullets(s, 0.8, 1.9, 12.0, 4.8, [
    ("读懂比读懂语法难", "老项目最难的是“原来为什么这么写”，比如触发器维护文件夹计数"),
    ("修 Lint 不是压数字", "删掉默认语言的字符串后，中文翻译反而变成 ExtraTranslation，问题数不降反升"),
    ("标注要有克制", "每行都注释等于没注释，类头写清职责与设计意图价值更高"),
    ("验证要落到设备上", "编译通过不等于可用，状态栏错位、菜单项不出现都是装机后才发现的"),
], size=15)

prs.save(OUT)
print("saved:", OUT, "slides:", len(prs.slides._sldIdLst))
