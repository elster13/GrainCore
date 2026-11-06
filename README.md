# 粮芯智酿 GrainCore

> 以粮芯，守良心 —— 基于 OpenHarmony 的粮油酿造行业 AI 智能体原生应用

参赛赛题：基于 OpenHarmony 的行业 AI 智能体原生应用创新挑战赛（初赛阶段）
选题场景：粮油酿造工业（粮食浸出车间 / 酿造发酵罐区）

## 拿到这份源码后怎么跑

项目由两部分组成，**可以只跑其中一部分**：

| 跑什么 | 命令 | 效果 |
|---|---|---|
| 只跑 App | DevEco 打开 `app/`，点 Run | 能看、能判读，数据用内置的；顶部显示"本地数据" |
| App + 服务端 | 另开终端按 `server/README.md` 起服务 | 数据来自接口；智能问答调用真实模型；工单可落库 |

**只跑 App 不需要装 Python、不需要任何配置。** App 连不上服务端时会自动回落到内置数据，功能降级但不会报错。

要完整体验（模型对话、工单保存），需要在**某台电脑上**把 `server/` 跑起来，然后让 App 连到它。服务端不在手机里，也不会跟着 DevEco 一起启动——它是独立的 Python 程序。

环境要求：DevEco Studio 26.0（跑 App）；Python 3.10+（跑服务端，可选）。

## 交付物

| 交付物 | 路径 | 状态 |
|---|---|---|
| 技术方案 PDF（25 页 / 1.93 万字 / 3 图） | `docs/粮芯智酿-技术方案-V1.0.pdf` | ✅ 可提交 |
| 技术方案 DOCX（可编辑） | `docs/粮芯智酿-技术方案-V1.0.docx` | ✅ |
| 路演 PPT（13 页 / 含 5 张原型） | `ppt/粮芯智酿-路演PPT-V1.0.pptx` | ✅ 团队信息待填 |
| 演示视频脚本（6 镜 / 4'30"） | `video/02-演示视频脚本.md` | ✅ 成片待录 |
| 界面原型 ×5 | `assets/prototypes/` | ✅ |
| 架构图 ×3 | `assets/diagrams/` | ✅ |
| 应用工程（ArkTS / Stage） | `app/` | ⚠️ 待 DevEco 编译 |

## 文档索引

| 文件 | 内容 |
|---|---|
| `docs/00-命名与品牌规范.md` | 命名定案、Slogan、配色、Logo 方向、痛点—能力对应 |
| `docs/01-交付计划.md` | 交付物验收标准、文档 8 章结构、PPT 规划、视频分镜、里程碑、风险 |
| `docs/03-提交清单.md` | 赛题要求逐条对照、硬指标自检、提交前待办 |
| `docs/04-路演讲稿与答辩问答.md` | 逐页讲稿 4'40"、16 条高频问答、现场应急方案 |
| `docs/05-报名与作品信息.md` | 100/300 字简介、三条创新点、技术关键词、OpenHarmony 能力清单 |

## 工程结构

```
GrainCore/
├─ docs/            文档与最终 PDF/DOCX
├─ assets/
│  ├─ diagrams/     端云协同架构、原生应用架构、Agent 决策闭环
│  └─ prototypes/   驾驶舱、罐区总览、罐详情、Agent 对话、巡检
├─ ppt/             13 页路演 PPT + slides/ 逐页 PNG
├─ video/           视频脚本
├─ app/             OpenHarmony 应用工程（DevEco 打开此目录）
├─ tools/           全部生成脚本（图、原型、PPT、文档、PDF）
└─ research/        预留素材目录
```

## 一键复现

```powershell
$py  = "C:\Users\elster\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe"
$node= "C:\Users\elster\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\node\bin\node.exe"
$base= "C:\Users\elster\Documents\deepseek-harness\default-workspace\GrainCore"

& $py "$base\tools\make_diagrams.py"     # 3 张架构图
& $py "$base\tools\make_prototypes.py"   # 5 张界面原型
& $py "$base\tools\make_ppt.py"          # 13 页幻灯片 + pptx
& $py "$base\tools\build_docx.py"        # 技术方案 docx
& $py "$base\tools\build_html.py"        # 技术方案 html（供打印）
& $node "$base\tools\cdp_print.js" "$base\docs\.build\技术方案.html" "$base\docs\粮芯智酿-技术方案-V1.0.pdf"
```

> 最后一步用 Edge 无头浏览器打印，需要放宽沙箱权限一次；其余步骤纯 Python，无外部依赖。

## 环境事实

- 本机：Windows + DevEco Studio 26.0 + OpenHarmony SDK API 26 + 模拟器（Mate 70 Pro）。
- 本机**没有** LibreOffice、没有 ffmpeg；Word / PowerPoint 的 COM 自动化在 DSH 沙箱内不可用。
- `hvigorw` 命令行构建在本沙箱内不可用（符号链接 EPERM），构建需在 DevEco Studio 内进行。
