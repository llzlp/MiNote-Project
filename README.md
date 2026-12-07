# 小米便签（MiNote）开源软件阅读、分析与维护

面向《软件工程》课程「综合实践一：阅读、分析和维护高质量开源软件」的结对实践仓库。
开源项目对象：**小米便签 MiNote**（MiCode/Notes，Apache-2.0，Java / Android，万行量级）。

## 仓库结构

```
MiNote-Project
├── src/                        源码（Android Studio 工程，可直接打开构建）
│   ├── app/src/main/java/net/micode/notes/
│   │   ├── data/               数据访问层：ContentProvider、数据库帮助类、联系人
│   │   ├── model/              领域模型层：Note、WorkingNote
│   │   ├── tool/               通用工具层：资源解析、备份恢复、日夜模式助手
│   │   ├── ui/                 界面层：列表、编辑、提醒、设置等 Activity
│   │   ├── widget/             桌面小部件
│   │   └── gtask/              Google Tasks 同步（历史功能，仅保留可编译）
│   └── app/src/main/res/       布局、菜单、样式、字符串等资源
├── doc/                        全部过程与交付文档
│   ├── 01-泛读报告/            开源代码阅读、标注和维护文档（含 UML 图）
│   ├── 02-质量分析报告/        开源软件质量分析报告
│   ├── 03-标注成果/            标注统计表与标注样例
│   ├── 04-维护设计/            维护设计方案、维护后类图
│   ├── 运行截图/               维护后软件运行截图
│   ├── 软件包/                 可安装的 APK
│   ├── 汇报PPT/
│   ├── 技术博客/
│   └── 脚本/                   文档生成与代码统计脚本（可复现）
└── 工具/PortableGit/           便携版 Git（仅本机使用，已被 .gitignore 忽略）
```

## 构建与运行

1. 用 Android Studio 打开 `src` 目录（不是仓库根目录）。
2. SDK 路径由 `src/local.properties` 指明，本机为 `D:\Android\Sdk`。
3. 命令行构建：

```powershell
$env:JAVA_HOME = "C:\Program Files\Android\Android Studio\jbr"
cd src
.\gradlew.bat :app:assembleDebug
```

4. 装机验证：`adb install -r app\build\outputs\apk\debug\app-debug.apk`

工具链版本：Gradle 9.6.0 / AGP 9.4.0 / compileSdk 37 / minSdk 24 / targetSdk 33 / JDK 21(JBR)。

## 分支规范

| 分支 | 用途 |
| --- | --- |
| `master` | 最终稳定可演示版本，只接受来自 `develop` 的合并 |
| `develop` | 集成分支，两人的阶段成果在此汇总 |
| `a_branch` | 成员 A 的工作分支（界面层 `ui`、`widget`） |
| `b_branch` | 成员 B 的工作分支（数据层 `data`、`model`、`tool`、`gtask`） |

提交约定：小步提交，每完成一个可验证的小目标就提交一次，提交信息写明「做了什么 + 为什么」。

## 维护内容一览

| 序号 | 类别 | 名称 | 说明 |
| --- | --- | --- | --- |
| 0 | 适应性维护 | 构建体系迁移 | Eclipse/ADT 结构迁移到 Gradle + AGP 9，修复 API 变更导致的编译错误 |
| 1 | 新增功能 | 便签字数统计 | 编辑页底部实时显示字数与行数 |
| 2 | 新增功能 | 一键插入当前时间 | 光标处插入 `yyyy-MM-dd HH:mm` 时间戳 |
| 3 | 新增功能 | 夜间模式 | 设置页开关，列表与编辑界面切换深色配色 |

## 许可

原始代码版权归 MiCode Open Source Community，遵循 Apache License 2.0；本仓库仅用于课程学习与研究。

## 维护功能清单

本次维护在原始 MiNote 基础上新增 15 项功能，详见 `doc/04-维护设计/维护设计文档.md`：

- 便签字数统计、字数超限提醒
- 一键插入当前时间、插入日期
- 夜间模式（含跟随系统）
- 便签置顶、列表显示字数
- 导出 Markdown、导出 HTML
- 复制便签、便签信息对话框
- 便签标签、回收站恢复
- 构建体系迁移（Eclipse → Gradle + AGP 9）

## 构建与验证

```bash
# 编译（需设置 JAVA_HOME 指向 Android Studio 自带 JBR）
cd src
./gradlew :app:assembleDebug
# 产物
# src/app/build/outputs/apk/debug/app-debug.apk
```

## 质量数据

- 代码规模：40 个文件 / 10299 行 / 471 个方法 / 平均圈复杂度 3.14
- Lint：初次扫描 150 条，维护后降至 85 条
- 详见 `doc/02-质量分析报告/` 与 `doc/03-标注成果/代码度量报告.md`

## 文档索引

| 目录 | 内容 |
|---|---|
| `doc/01-泛读报告/` | 泛读报告（含标注与维护说明） |
| `doc/02-质量分析报告/` | 质量分析报告、Lint 扫描结果 |
| `doc/03-标注成果/` | 代码度量报告与数据 |
| `doc/04-维护设计/` | 维护设计文档 |
| `doc/UML源文件/` | 用例图、包图、类图（PlantUML + PNG） |
| `doc/技术博客/` | 每周技术博客 |
| `doc/运行截图/` | 功能验证截图 |
