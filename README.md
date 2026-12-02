# harmonyos-dev-suite

鸿蒙应用**开发**与**安装部署**一体化技能包，为 AI 编码助手提供离线可查的 HarmonyOS 开发资料与可复用的部署排障经验。

把原本分散的两份资源合并为一份可分发技能压缩包：

| 组件 | 作用 | 来源 |
| --- | --- | --- |
| `hmos-arkui-develop-skill/` | ArkTS/ArkUI 编码约束 + API 签名速查 | [Ranlove99/harmonyos-app-expert](https://github.com/Ranlove99/harmonyos-app-expert) |
| `harmony-next/` | 鸿蒙 API 离线文档快照 + DevEco/命令行工具/模拟器/UI 自动化/Profiler 脚本 | [linhay/harmony-next.skills](https://github.com/linhay/harmony-next.skills) v1.3.37 |
| `references/` | 构建安装实战手册 + 运行时疑难手册 | 本仓库新增（真机验证） |

## 安装

下载根目录的 `harmonyos-dev-suite.skill.zip`，解压后把 `harmonyos-dev-suite/` 整个目录放进技能目录：

```bash
# 用户级（所有项目可用）
unzip harmonyos-dev-suite.skill.zip -d ~/.workbuddy/skills/
```

也可通过支持 `.skill.zip` 的技能安装流程直接导入。

## 目录结构

```
harmonyos-dev-suite/
├── SKILL.md                      # 入口与路由表（先读这个）
├── references/
│   ├── build-and-install.md      # 构建/签名/装机链路 + 高频失败码
│   └── runtime-pitfalls.md       # 播放器/后台/折叠屏/主题等运行时坑
├── scripts/
│   └── package_skill.py          # 重新打包用（不依赖 git）
├── hmos-arkui-develop-skill/     # ArkTS/ArkUI 编码约束
│   ├── SKILL.md
│   ├── r/quick-apis/             # 18 类 API 速查
│   ├── r/quick-rules/            # 15 类编码约束
│   ├── r/style-guide.md
│   └── tc/code_gen_cases.json
├── harmony-next/                 # API 离线快照 + 自动化脚本
│   ├── SKILL.md
│   ├── ISSUE_GUIDE.md
│   ├── references/               # 4240 篇离线文档
│   ├── scripts/                  # hdc / HVD / uitest / Profiler 包装器
│   └── tests/
└── BUILD_INFO.json               # 打包时生成
```

## 使用

技能触发后先读顶层 `SKILL.md` 的路由表，按任务类型进入对应子目录：

- **写 `.ets` / 查组件 API** → `hmos-arkui-develop-skill/SKILL.md`
- **查 SDK 接口声明 / 错误码** → `harmony-next/references/INDEX.md`
- **构建签名装机** → `references/build-and-install.md`
- **运行时疑难排障** → `references/runtime-pitfalls.md`
- **DevEco 私有接口 / 模拟器 / UI 自动化 / Profiler** → `harmony-next/SKILL.md`

### 两条最容易踩的坑

1. **签名配置不能省**：`build-profile.json5` 的 `products[0]` 必须含 `"signingConfig": "default"`，否则只产 unsigned 包，装机报 `9568320`。
2. **`compatibleSdkVersion` 写最低兼容值**（如 `"5.0.0(12)"`），不要写当前 SDK 版本，否则设备判不兼容（`00401019`）。

更多见 `references/build-and-install.md` 与 `references/runtime-pitfalls.md`。

## 重新打包

```bash
cd harmonyos-dev-suite
python3 scripts/package_skill.py --output-dir ../dist
```

产出的 `harmonyos-dev-suite.skill.zip` 内含 `BUILD_INFO.json`，记录版本、内容指纹与各组件来源。该脚本不依赖 git 仓库。

## 校验

```bash
cd harmonyos-dev-suite/harmony-next && python3 -m unittest discover -s tests
```

`test_packaging_docs` 依赖上游仓库级文件（README、package.json、smoke-set.md），在纯技能安装态下会 skip 或失败，属预期。

## 许可与来源

本仓库打包了 [linhay/harmony-next.skills](https://github.com/linhay/harmony-next.skills)（Apache-2.0）与 `harmonyos-app-expert` 插件中的 ArkUI 技能内容，各自的许可与版权声明保留在对应子目录内。

`references/` 与 `scripts/package_skill.py` 为本仓库新增部分。
