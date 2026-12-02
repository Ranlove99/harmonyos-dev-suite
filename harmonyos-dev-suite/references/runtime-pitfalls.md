# 运行时疑难实战手册

真机验证过的运行时结论。多数是"编译通过、运行即挂"的坑，**读报错文案通常猜不到根因**。

## 1. AVPlayer：非法状态赋值不抛异常，而是进 `on('error')`

这是本包最贵的一条，曾表现为「所有台都播放失败」。

**机制**：给 AVPlayer 属性赋值时若当前状态不允许，**不会抛同步异常**，而是异步发到 `on('error')` 回调。业务侧若把这个 error 当成"源失效"，就会触发换源/重试死循环。

具体踩坑：为"折叠后重接 surface"写了 `p.surfaceId = id` + `p.videoScaleType = ...`，在 playing/idle 下被拒 → error 回调 → 被当成源失效 → 疯狂换源 → 表现为全部播放失败。

日志特征：

```
Operate Not Permit: ... unsupport video scale operation
the attribute(SurfaceID) can only be set in the initialized state
```

### 修法（三条一起上）

1. 用 `private playerState` 跟踪 `stateChange`，`applyScaleType()` 加 `canSetScale()` 守卫——**只有 prepared / playing / paused / completed 可设 `videoScaleType`**。
2. `surfaceId` **只在 `initialized` 状态设**。尺寸变化不重设 surface：改 XComponent 的宽高，surface 由系统跟着变。
3. `onAttemptFailed` 里**过滤含 `Operate Not Permit` 的错误**，不当成流失效。

### `audioInterruptMode` 不能在 initialized 设

设了会触发 error 回调，把随后的 `prepare()` 带崩（日志 `state=error` + `failed to prepare`），**第一条源必挂**。

只设这个就够：

```ts
p.audioRendererInfo = {
  usage: audio.StreamUsage.STREAM_USAGE_MUSIC,
  rendererFlags: 0
};
```

## 2. 后台播放没声：usage 必须是 MUSIC

"长时任务申请成功但没声"的根因：**视频源默认 usage 是 `STREAM_USAGE_MOVIE`**，切后台/息屏会被系统静音。

```ts
// ✅ 必须在 prepare 之前、initialized 状态设置
p.audioRendererInfo = { usage: audio.StreamUsage.STREAM_USAGE_MUSIC, rendererFlags: 0 };
```

配合配置：

- `module.json5` 加 `ohos.permission.KEEP_BACKGROUND_RUNNING`
- ability 配 `backgroundModes: ["audioPlayback"]`
- 起播成功时 `backgroundTaskManager.startBackgroundRunning(ctx, BackgroundMode.AUDIO_PLAYBACK, wantAgent)`，离开页面 stop

### 双播放器抢焦点

前后台各用一个播放器会互相抢音频焦点。切后台时必须先设置 `leavingForeground` 标志，**阻止画面播放器自动续播**，让后台播放器拿到焦点。

### 验证方法

后台播放时用 `hdc` 查音频流，确认本应用的 `streamUsage=1(MUSIC)`、`rendererState=2(RUNNING)`，进程持续存活。

## 3. 画面比例：AVPlayer 没有"留黑边"档

`videoScaleType` 只有 `FIT`（拉伸）和 `FIT_CROP`（裁剪），**没有 contain**。所以"尊重原视频"必须自己算 surface 尺寸：

- `p.on('videoSizeChange')` 拿到真实 `srcW` / `srcH`
- 竖屏视频带高度 = `vpW / 比例`，XComponent 宽高按比例算并居中
- `scaleType` 仅"铺满"用 `FIT_CROP`
- 比例选择用 `.bindMenu(MenuElement[])`：auto / 16:9 / 4:3 / cover / stretch，存 prefs

## 4. 旋转/折叠不重载：不要重建 XComponent

**把 XComponent 放在根 Stack 的第 0 个子节点，且永不放进 if 分支**。横竖屏只改它的 height 与 margin：

- 竖屏 height = `round(vpW * 9 / 16)`
- 横屏 = `'100%'`

之前用两个 XComponent 分树渲染，旋转必然重建 surface → 重新 prepare。

### 折叠屏展开后比例失效：三层修

1. `refreshWindowSize()` 读不到有效 rect 时回退 `display.getDefaultDisplaySync()`
2. `setRatio()` 里先重取窗口尺寸，再 `applyScaleType()`，80ms 后 `refreshSurface()`
3. `refreshSurface()` 重新 `xc.getXComponentSurfaceId()` 并把 id 赋给 player

另外：`windowSizeChange` 在折叠动画期间会给一堆**中间尺寸** → 160ms 合并 + 250ms 延迟取 `win.getWindowProperties().windowRect`；同时监听 `display.on('foldStatusChange')`。

## 5. 全屏返回：分层处理

`NavDestination` 的 `.onBackPressed` 分层：先关面板 → 退全屏 → 再默认返回。用户预期是"全屏时侧滑返回回到小屏，而不是退出播放页"。

## 6. 直播进度条：实测不可拖

直播源实测 `AVPlayer.duration = -1`、`currentTime = -1`。SDK 也写明 `timeUpdate` / `durationUpdate` 在直播不支持。

所以做成**自适应**，不要伪造可拖进度条：

- `syncDuration(d > 1000)` 才显示可拖进度条（回放/时移源）
- 直播显示「● 直播中 · 该源不支持拖动进度」
- 拖动：`onChange(value, mode)` 中 Begin/Moving 只更新滑块（seeking 标记防定时刷新覆盖），End/Click 才 `p.seek(value, SEEK_CLOSEST)`
- `seek` 同样加状态守卫 `canSeek()`，error 回调过滤 seek / `Operate Not Permit` 关键字防误换源

## 7. 主题切换：静态 getter 转发

想做可切换主题又不改页面代码：把颜色门面类的属性全改成 **static getter**，转发到 `@ObservedV2` 单例的 `@Trace` 字段。

```ts
static get text(): string { return theme.palette().text }
```

ArkTS 支持该写法，页面里 `C.text` 不动，切主题时 getter 读到的新值会正确触发重渲染。

### 必须显式设置的输入框颜色

`TextInput` / `TextArea` 必须显式设 `.fontColor()` `.placeholderColor()` `.caretColor()`。不设就是系统默认色，深色模式下默认白字，压在浅色卡片上等于隐形。

### 强调色按钮上的文字

**别写死 `#FFFFFF`**——深色主题的 accent 是亮色，白字会糊。用主题里的 onAccent。

### 主题不重绘的坑

每个会画颜色且会被缓存的组件都要 `@StorageLink('themeKey')` 并在 build 里**真读一次**（如 `Theme.of(this.themeKey).palette.xxx`），否则不重绘。

主题面板用 ForEach 时键不变不会重建子项，选中态会卡住 → 改成固定个数的 @Builder 项。

## 8. 其他 ArkTS 运行时坑

- **ArkTS**：`[ {..} ].concat(x)` 报 `arkts-no-noninferrable-arr-literals`，必须先 `const rec: T = {...}` 再 `[rec].concat(...)`。
- **`@Builder` 不要传函数类型参数**，改成传字符串 kind 在内部 switch。
- **`NavPathStack.getParamByName()` 返回 `unknown[]`**，必须 `as Object[]`，否则编译报 `Type 'unknown[]' is not assignable to type 'Object[]'`。
- **`Circle().fill()`** 在 compatibleSdk 12 下报「fill API 需 SDK 26」，改用 Row + borderRadius + backgroundColor。
- **明文 HTTP 默认允许**（不必配 networkSecurityConfig），只要 `ohos.permission.INTERNET`。
- **`Refresh` 包 `WaterFlow`** 必须给 WaterFlow 加 `.edgeEffect(EdgeEffect.Spring, { alwaysEnabled: true })`，否则下拉没有弹性位移。
- **首页计数**用 `UserData.xxx()` + 读一次 `this.userRevision` 派生，不要只靠 @Watch 更新 @State，否则从播放页返回时可能停在旧值。
- **字符串比较排序**会把 CCTV-10 排在 CCTV-2 前，改成数字补零比较。
