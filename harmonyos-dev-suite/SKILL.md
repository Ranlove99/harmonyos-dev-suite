---
name: harmonyos-dev-suite
description: HarmonyOS 应用开发与安装部署的一体化技能包。写 .ets / ArkTS / ArkUI 页面与组件时先查 ArkTS 编码约束与 API 签名速查；需要查 HarmonyOS SDK 接口声明、搭建 DevEco 工程、配置签名、构建 HAP、安装到真机或模拟器、抓取 hilog 排障、跑 UI 自动化或 Profiler 离线分析时使用本包。合并了 ArkUI 编码约束速查、鸿蒙 API 离线文档快照、DevEco/命令行工具/模拟器自动化脚本与真机实战排障手册。触发词 — .ets、ArkTS、ArkUI、HarmonyOS、鸿蒙、hvigor、assembleHap、hdc install、应用签名、DevEco、真机调试、模拟器。
metadata:
  version: "1.0.0"
---

# HarmonyOS 开发与安装部署技能包

面向「写鸿蒙代码 → 构建 → 签名 → 装机 → 抓日志排障」的完整链路。三块内容按需取用，**不要全量加载**。

本目录即技能根目录，下文 `$SUITE_DIR` 指包含本 `SKILL.md` 的目录。

```bash
SUITE_DIR="<本 SKILL.md 所在目录>"
```

## 路由

| 任务 | 去哪 | 读法 |
| --- | --- | --- |
| 写/改 `.ets`、组件 API 签名、ArkTS 语法报错 | `hmos-arkui-develop-skill/SKILL.md` | 先读其 `r/quick-rules/_index.md` 与 `r/quick-apis/_index.md`，**用 Grep 取卡片，不要整读大文件** |
| 查 HarmonyOS SDK 接口声明（`@ohos.*`、错误码、C API） | `harmony-next/references/INDEX.md` | 先在 INDEX 命中路径，再打开对应 `.md`；**先命中再打开** |
| 建工程、签名、构建 HAP、装机、跑起来 | `references/build-and-install.md` | 本包实战手册，含 `9568320`、`compatibleSdkVersion` 等高频坑 |
| 播放器/后台/折叠屏/主题等运行时疑难 | `references/runtime-pitfalls.md` | 本包实战手册，含 AVPlayer 状态守卫等血泪结论 |
| DevEco 私有接口、命令行工具、模拟器 HVD、UI 自动化、Profiler | `harmony-next/SKILL.md` | 该文件是独立完整技能，按其 Routing 段进入 |
| 官方 guide 离线页、模板工程、测试与发布 | `harmony-next/references/` | 见 `harmony-next/references/INDEX.md` |

## 快速判断：该不该先查表

**只要准备写组件代码，就先查两张表**，这是本包最高频的价值点：

1. **API 签名** — `hmos-arkui-develop-skill/r/quick-apis/_index.md` 定位组件所在分类文件，用 `Grep "^#{3,4} 组件名" <文件> -A 45` 取卡片。签名必须照搬，不得凭记忆改写、增减参数或改变参数类型。
2. **编码约束** — `hmos-arkui-develop-skill/r/quick-rules/_index.md` 按任务特征查规则文件，提前预防编译期和运行期错误。

组件 → 必查规则文件的交叉索引见 `hmos-arkui-develop-skill/SKILL.md` 的对照表（List/Grid/WaterFlow → 12-layout + 06-rendering；Navigation → 08-navigation；状态装饰器 → 05-state；以此类推）。

## 开发与安装主链路

完整命令序列、签名配置与常见失败码见 **`references/build-and-install.md`**。最短路径：

```bash
export DEVECO_SDK_HOME=/Applications/DevEco-Studio.app/Contents/sdk
export NODE_HOME=/Applications/DevEco-Studio.app/Contents/tools/node
export JAVA_HOME=/Applications/DevEco-Studio.app/Contents/jbr/Contents/Home
export PATH="$NODE_HOME/bin:$JAVA_HOME/bin:$PATH"
/Applications/DevEco-Studio.app/Contents/tools/hvigor/bin/hvigorw \
  assembleHap --mode module -p product=default -p buildMode=debug --no-daemon
hdc install -r entry/build/default/outputs/default/entry-default-signed.hap
```

## 铁律

- **不确定就查文档**：API 签名、入参、返回值以本包内文本为准，不凭经验补全。
- **签名配置不能省**：`build-profile.json5` 的 `products[0]` 必须含 `"signingConfig": "default"`，否则只产 unsigned 包，装机报 `9568320`。
- **`compatibleSdkVersion` 写最低兼容值**（如 `"5.0.0(12)"`），不要写当前 SDK 版本，否则设备判不兼容（`00401019`）。
- **改完 .ets 立刻确认磁盘 mtime**：DevEco 打开文件时会用旧缓冲区覆盖磁盘改动，导致改动凭空消失。
- **AVPlayer 属性非法状态赋值不抛异常，而是进 `on('error')`**：必须用状态守卫（`prepared/playing/paused/completed` 才可设 `videoScaleType`；`surfaceId` 仅 `initialized` 可设），否则会被误判成"源失效"而疯狂换源。
- **不要全量读取**：先在索引命中路径，再打开对应 `.md`。
- **ArkUI 优先声明式**：示例优先 `@Entry` / `@Component` / `build()`（除非文档明确是 NDK 或系统服务）。

## 子包说明

- `hmos-arkui-develop-skill/` — ArkTS/ArkUI 编码约束与 API 速查。原名 `hmos-arkui-develop-skill`，源自「鸿蒙 App 开发专家」插件（`Ranlove99/harmonyos-app-expert`）。
- `harmony-next/` — HarmonyOS API 离线文档快照 + DevEco/命令行工具/模拟器/UI 自动化/Profiler 脚本。原样保留，目录名不可改（其内部脚本与测试硬编码了 `harmony-next/` 路径）。
- `references/` — 本包新增的实战手册：构建安装链路与运行时疑难。

## 子包自检

`harmony-next/` 是自带测试的独立技能，可直接运行：

```bash
cd "$SUITE_DIR/harmony-next" && python3 -m unittest discover -s tests
```

其中 `test_packaging_docs` 依赖上游仓库级文件（README、package.json、smoke-set.md），在纯技能安装态下会 skip 或失败，属预期。
