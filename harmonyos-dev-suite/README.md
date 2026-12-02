# harmonyos-dev-suite

鸿蒙应用**开发**与**安装部署**一体化技能包。把三份原本分散的资源合并成一份可分发的技能压缩包：

| 组件 | 作用 | 来源 |
| --- | --- | --- |
| `hmos-arkui-develop-skill/` | ArkTS/ArkUI 编码约束 + API 签名速查 | [Ranlove99/harmonyos-app-expert](https://github.com/Ranlove99/harmonyos-app-expert) |
| `harmony-next/` | 鸿蒙 API 离线文档快照 + DevEco/命令行工具/模拟器/UI 自动化/Profiler 脚本 | [linhay/harmony-next.skills](https://github.com/linhay/harmony-next.skills) |
| `references/` | 构建安装实战手册 + 运行时疑难手册（真机验证） | 本包新增 |

## 安装

把压缩包解压后，把 `harmonyos-dev-suite/` 整个目录放进技能目录：

```bash
# 用户级（所有项目可用）
unzip harmonyos-dev-suite.skill.zip -d ~/.workbuddy/skills/
```

也可直接用 WorkBuddy 的技能安装流程导入该 `.skill.zip`。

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

## 重新打包

```bash
cd harmonyos-dev-suite
python3 scripts/package_skill.py --output-dir ../dist
```

产出的 `harmonyos-dev-suite.skill.zip` 内含 `BUILD_INFO.json`，记录版本、内容指纹与各组件来源。

## 校验

```bash
cd harmonyos-dev-suite/harmony-next && python3 -m unittest discover -s tests
```

`test_packaging_docs` 依赖上游仓库级文件（README、package.json、smoke-set.md），在纯技能安装态下会 skip 或失败，属预期。

## 许可与来源

打包内容保留各自上游的许可与版权声明。本包新增的 `references/` 与 `scripts/` 部分为本项目原创。
