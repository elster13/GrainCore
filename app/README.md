# GrainCore 应用工程（OpenHarmony · ArkTS · Stage 模型）

基于 DevEco Studio 26.0 模板搭建，`compatibleSdkVersion 6.1.1(24)`，`runtimeOS: HarmonyOS`。
包名 `com.graincore.liangxin`，模块 `entry`。

## 目录

```
app/
├─ AppScope/app.json5                 应用级配置（bundleName / 图标 / 名称）
├─ build-profile.json5                产物与 SDK 版本
├─ hvigor/hvigor-config.json5         构建器版本
└─ entry/src/main/
   ├─ module.json5                    模块与 Ability 声明
   ├─ ets/
   │  ├─ entryability/EntryAbility.ets 入口，加载 pages/Index
   │  ├─ common/Theme.ets              设计令牌（禾绿/麦金/告警红）
   │  ├─ model/TankModels.ets          统一物模型：罐 / 建议 / 工单 / 消息
   │  ├─ service/
   │  │  ├─ MockRepo.ets               12 个罐的演示数据 + 趋势 + 工单
   │  │  ├─ ProcessBrain.ets           工艺求解：风险分、目标温度、通风时长
   │  │  └─ AgentRuntime.ets           Agent 时序：工具调用 + 流式输出
   │  ├─ components/
   │  │  ├─ KpiCard.ets                指标卡
   │  │  ├─ TankGauge.ets              罐体分层色带（核心可视化）
   │  │  └─ BottomBar.ets              底部导航
   │  └─ pages/
   │     ├─ Index.ets                  驾驶舱
   │     ├─ TankDetail.ets             罐详情 + 一罐一策
   │     └─ AgentChat.ets              Agent 对话（流式）
   └─ resources/                       字符串、颜色、图标、路由表
```

## 三个页面对应原型

| 页面 | 对应原型 | 关键交互 |
|---|---|---|
| `Index.ets` | `assets/prototypes/p1-dashboard.png` | KPI 卡、风险罐列表、Agent 入口 |
| `TankDetail.ets` | `p3-tankdetail.png` | 分层温度色带、48h 趋势、建议卡「确认执行」 |
| `AgentChat.ets` | `p4-agentchat.png` | 工具调用卡片 + 逐字流式回答 |

## 现在哪些是真、哪些是假

| 部分 | 状态 |
|---|---|
| 页面、组件、状态管理 | 真代码，ArkTS + Stage 模型 |
| 工艺计算 ProcessBrain | 真公式（温度越界 + 水分 + 层间温差加权） |
| 遥测数据 MockRepo | Mock（12 个罐写死），预留替换为 RDB + MQTT |
| Agent 工具调用 / 流式 | Mock 时序，接口形状与真实一致（`AskHooks`） |
| 大模型 API | 未接，`AgentRuntime` 里预留 `ModelGateway` 位置 |

## 怎么跑

1. DevEco Studio 打开 `app` 目录（不是 GrainCore 根目录）。
2. 首次打开会提示同步 hvigor / ohpm，点 Sync。
3. 选模拟器（Mate 70 Pro）或真机，点 Run。
4. 若要接真实模型：在 `AgentRuntime.ask()` 里把本地流替换为 `@ohos.net.http` 的 SSE 请求，并把 API Key 放 HUKS 或 Asset Store，不要硬编码。

## 已知未完成

- 未做编译验证：本机 DSH 沙箱禁止写入 `~/.hvigor`，命令行 `hvigorw assembleHap` 被拦（EPERM），需要在 DevEco 里构建。
- 巡检页（p5）尚未实现，优先级低于前三个页面。
- 跨设备流转（分布式数据对象）只写在方案里，代码里未接。
