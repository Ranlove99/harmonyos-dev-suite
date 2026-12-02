# 构建 · 签名 · 安装 实战手册

面向 macOS + DevEco Studio 命令行构建 HarmonyOS HAP 并装机到真机的完整链路。所有内容来自真机（ALT-AL10 折叠屏）实测验证，不是推测。

## 1. 环境变量（缺一即失败）

DevEco Studio 自带完整工具链，构建必须显式导出这三个变量：

```bash
export DEVECO_SDK_HOME=/Applications/DevEco-Studio.app/Contents/sdk
export NODE_HOME=/Applications/DevEco-Studio.app/Contents/tools/node
export JAVA_HOME=/Applications/DevEco-Studio.app/Contents/jbr/Contents/Home
export PATH="$NODE_HOME/bin:$JAVA_HOME/bin:$PATH"
```

`DEVECO_SDK_HOME` 指向 **SDK 根目录**，不是 `sdk/default`。

## 2. 构建

```bash
cd <工程根目录>
/Applications/DevEco-Studio.app/Contents/tools/hvigor/bin/hvigorw \
  assembleHap --mode module -p product=default -p buildMode=debug --no-daemon
```

产物：`entry/build/default/outputs/default/entry-default-signed.hap`

### 缓存陷阱

改过 SDK 或构建配置后，hvigor 会命中旧缓存：

- DevEco 启动时把 SDK 描述缓存进内存（build.log 里的 `sdkInfo:` 行），**改动后必须完全退出 IDE 重开**。
- hvigor 另有独立的 SDK 版本缓存，需删 `.hvigor/cache` + `entry/build`（IDE 里 Clean Project），否则报 `00303312 Cannot find the corresponding SDK version`。

## 3. 签名：两个高频失败码

### `9568320 no signature file`

**别往 releaseType 方向查**，真实原因几乎总是下面这个：

`build-profile.json5` 的 `products[0]` 缺 `"signingConfig": "default"`，hvigor 就不注册 SignHap 任务，只产 unsigned 包（`entry-default-unsigned.hap`）。

```json5
{
  "products": [
    {
      "name": "default",
      "signingConfig": "default",   // ← 关键，就这一行
      ...
    }
  ],
  "signingConfigs": []   // 保持空是正常的
}
```

`signingConfigs: []` 保持空**不是**问题：DevEco 从 `.sign/sign-config.json5` 读证书材料，同机装成功的工程都是这个结构。补上 `signingConfig` 后清 `.hvigor/cache` + `entry/build` 重编，日志应出现 `Finished :entry:default@SignHap`。

### `00401019 compatibleSdkVersion 和 releaseType 与设备不匹配`

这条文案会把人带偏。真实原因通常是 **`compatibleSdkVersion` 写得太高**：

```json5
// AppScope/app.json5
{
  "app": {
    "bundleName": "com.example.app",
    "versionCode": 1000000,
    "versionName": "1.0.0",
    "minAPIVersion": 12,          // 与 compatibleSdkVersion 对应
    "targetAPIVersion": 26
  }
}
```

写 `"26.0.1"` 会让 HAP 的 `minAPIVersion=260001026`，要求设备 ≥26.0.1；设备是 26.0.0 就拒装。**正确写法是写最低兼容值**：

```json5
"compatibleSdkVersion": "5.0.0(12)",   // 最低兼容 API 12
"targetSdkVersion": "26.0.1",
"signingConfig": "default"
```

Beta1 SDK 打出的包在正式版设备上**可以**安装（设备上已有 Beta1 包在跑）。判断是否已过版本关：`hdc install` 报 `9568320 no signature file` 就说明只剩签名这一步。

### 不要动的两件事

- **别改 DevEco 自带 SDK 的 releaseType 元数据**（`sdk-pkg.json` / `oh-uni-package.json`）。改了不解决问题，还会撞 hvigor 版本配对校验 `00303312`。改完必须还原。
- **别在 AppScope/app.json5 写 apiReleaseType**。schema 只接受 `Beta1`/`Release1`/`Canary1` 这类带序号值，且构建时仍被 SDK 值覆盖，无效。

## 4. 安装与启动

```bash
hdc list targets                      # IP 会变，每次现查
hdc install -r entry-default-signed.hap
hdc shell aa start -a EntryAbility -b com.example.app
```

调试签名（AGC 自动签名）由 DevEco 生成、绑定设备 UDID，本地无法伪造。必须用户在 DevEco 勾选 *Project Structure > Signing Configs > Automatically generate signature*。证书按 bundleName 绑定，**不能挪用**给别的包名。

## 5. 装机后验证

```bash
hdc shell aa dump -a                  # 先确认前台是哪个应用
hdc shell uitest dumpLayout -p /data/local/tmp/layout.json -a
hdc shell uitest screenCap -p /data/local/tmp/screen.png
hdc file recv /data/local/tmp/layout.json
```

### 设备侧自动化的坑

- `uitest dumpLayout` 对**后台窗口**返回空树。目标应用不在前台时读不到控件。
- `uitest uiInput inputText <x> <y> "<text>"` 会**丢字符**（`http://192.168.2.116:18099` 被注入成 `:ht//1`）。改成 `uiInput text <单字符>` 逐个注入 + 0.25s 间隔更可靠。
- `swipe` / `drag` / `fling` 都**驱动不了 Refresh 的 pan 手势**（Refresh 状态日志完全不出）；`uinput -T -m` 在该 ROM 上恒报 `invalid coordinate value`。→ 设备侧自动化校验下拉刷新不可行，需真手指；改为加「刷新」按钮兜底并验证 Refresh 联动。
- **用户可能在用手机**，注入手势会打到前台其他应用。**先看 `aa dump -a` 确认前台再操作**，不要在用户使用设备时长时间抢占。
- `dumpLayout` 可能返回陈旧窗口树（曾误判收藏数为 0）。判断前台要以 `aa dump -a` 为准。

## 6. 排查方法论

**先找同一台设备上已经装成功的同类工程**，直接对比它的 `build-profile.json5` / `app.json5` / 包内 `pack.info`——比读报错文案猜原因快一个数量级。

改完 .ets 立刻确认磁盘 mtime 比 IDE 最后保存时间新。DevEco 打开文件时会用旧缓冲区覆盖磁盘改动，曾导致整轮改动凭空消失。
