# 15. 跨语言 API 误用（写代码前必查）

> **来源**：2026-12-02 一次真实工程（ShiguangDiary）编译失败的 27 处 ERROR 归因。
> 27 处里 **16 处**是同一类：把 Node.js / Web / Python 的 API 习惯直接搬到鸿蒙，
> 签名对不上。错误呈"同一类反复错"（9 处 `openSync`、3 处 `TRUNCATE`、4 处 `stopPropagation`），
> 而不是零散分布——这是**记忆模板被复用**的特征，不是手滑。
>
> **铁律**：本文件所有签名均从本机 DevEco SDK 声明文件核实得出。
> 不同 SDK 版本可能有差异，**以你本机 `ets/api/*.d.ts` 为准**，不要凭记忆写。

---

## 核验声明文件的位置

| 用途 | 路径 |
|------|------|
| 通用 API 声明 | `<SDK>/default/openharmony/ets/api/*.d.ts` |
| **UI 组件与事件类型** | `<SDK>/default/openharmony/ets/component/common.d.ts` |
| kit 聚合声明（决定 `xxx` 实际指向谁） | `<SDK>/default/openharmony/ets/kits/@kit.*.d.ts` |

**kit 聚合声明是判定真实签名的关键**。同名导出在不同 kit 里可能指向不同模块，
只 grep 单个模块文件会得出错误结论（见下文 `fileIo` 案例）。

```bash
# 查某个 kit 里 xxx 到底来自哪个模块
grep -n "import xxx" <SDK>/default/openharmony/ets/kits/@kit.XXX.d.ts
```

---

## 规则

| 规则 | 说明 | 错误码 |
|------|------|--------|
| **禁止假设文件句柄是 number** | `fileIo.openSync` 返回 `File` 对象，fd 是它的 `.fd` 属性 | 10505001 |
| **禁止假设 `OpenMode.TRUNCATE` 存在** | 枚举成员是 `TRUNC`（0o1000） | 10505001 |
| **禁止用 `ClickEvent.stopPropagation()`** | `ClickEvent` 无此方法；改用 `onTouch`（`TouchEvent` 有） | 10505001 |
| **禁止假设 `FormInfo` 有 `id` 字段** | `FormInfo` 无 id；实例 ID 在 `onAddForm` 的 `want.parameters[IDENTITY_KEY]` | 10505001 |
| **禁止使用 `userAuth` 旧 `on/off/start` + 双参数回调** | 旧接口已废弃，改用 `getUserAuthInstance(AuthParam, WidgetParam)` + `IAuthCallback.onResult(result)` | 10505001 |
| **禁止用 `as unknown as` 做跨类型强转** | ArkTS 禁止显式 `unknown`（`arkts-no-any-unknown`），改用保留源引用直接读写 | 10505001 |

---

## 案例一：文件句柄 —— `File` 对象，不是数字

**这是本次最高频的错，9 处。**

Node.js 的 `fs.openSync()` 返回数字 fd，Web 的 `File` 是浏览器对象。
鸿蒙里 `fileIo.openSync()` 返回的是 **`File` 对象**，句柄要通过 `.fd` 取。

```typescript
// ❌ 错误：把返回值当数字 fd
const fd: number = fileIo.openSync(path, fileIo.OpenMode.WRITE_ONLY);
fileIo.writeSync(fd, buffer);
fileIo.closeSync(fd);

// ✅ 正确：File 对象，取 .fd
const file: fileIo.File = fileIo.openSync(path,
  fileIo.OpenMode.WRITE_ONLY | fileIo.OpenMode.CREATE);
try {
  fileIo.writeSync(file.fd, buffer);
} finally {
  fileIo.closeSync(file);
}
```

### 各函数收什么，别混用

| 函数 | 签名 | 传什么 |
|------|------|--------|
| `openSync(path, mode)` | → `File` | 返回 `File` 对象 |
| `writeSync(fd, buffer)` | `(fd: number, ...)` | **只收 number** → 传 `file.fd` |
| `readSync(fd, buffer)` | `(fd: number, ...)` | **只收 number** → 传 `file.fd` |
| `statSync(file)` | `(file: string \| number)` | 两者皆可 |
| `copyFileSync(src, dest)` | `(src: string \| number, dest: string \| number)` | **dest 收 fd** → 传 `file.fd` |
| `closeSync(file)` | `(file: number \| File)` | **两者皆可**，传 `file`（对象）最稳 |

> ⚠️ **`closeSync` 是唯一同时接受两者的**（`number | File`）。其余读/写类函数
> 一律只收数字 fd，必须传 `file.fd`；`copyFileSync` 的 **dest 也是 fd**，不是 File 对象。

**完整正确示例**（复制文件到 URI，dest 是 fd）：
```typescript
let file: fileIo.File | null = null;
try {
  file = fileIo.openSync(uri, fileIo.OpenMode.WRITE_ONLY | fileIo.OpenMode.TRUNC);
  fileIo.copyFileSync(srcPath, file.fd);   // dest 传 fd
  return true;
} finally {
  if (file !== null) {
    fileIo.closeSync(file);                 // 这里传对象
  }
}
```

### 陷阱：`fileIo` 与 `file.fs` 同名不同物

`@kit.CoreFileKit` 导出的 `fileIo` **实际来自 `@ohos.file.fs`**（新接口），
而 `@ohos.fileio` 是已废弃的旧模块（其 `openSync` 返回 `number`）。
两个模块的 `openSync` 签名**相反**：

| 模块 | `openSync` 返回 | `OpenMode.TRUNC` |
|------|-----------------|------------------|
| `@ohos.file.fs`（`@kit.CoreFileKit` 的 `fileIo` 指向这里） | `File` | ✅ 存在 |
| `@ohos.fileio`（已废弃） | `number` | ❌ 不适用 |

**查证方法**：
```bash
grep -n "import fileIo" <SDK>/default/openharmony/ets/kits/@kit.CoreFileKit.d.ts
# → import fileIo, {...} from '@ohos.file.fs';
```

写文件类代码一律用 `@kit.CoreFileKit` 的 `fileIo`，按 `File` 对象处理。

---

## 案例二：`OpenMode.TRUNC`，不是 `TRUNCATE`

POSIX 的 `O_TRUNC` 被记忆成了 `TRUNCATE`。实际枚举成员：

| 成员 | 值 | 含义 |
|------|-----|------|
| `READ_ONLY` | 0o0 | 只读 |
| `WRITE_ONLY` | 0o1 | 只写 |
| `READ_WRITE` | 0o2 | 读写 |
| `CREATE` | 0o100 | 不存在则创建 |
| **`TRUNC`** | **0o1000** | **截断已有内容** |
| `APPEND` | 0o2000 | 追加 |
| `NONBLOCK` | 0o4000 | 非阻塞 |
| `DIR` | 0o200000 | 必须是目录 |
| `NOFOLLOW` | 0o400000 | 不跟随符号链接 |
| `SYNC` | 0o4010000 | 同步写入 |

```typescript
// ❌ fileIo.OpenMode.TRUNCATE —— 不存在
// ✅
const file: fileIo.File = fileIo.openSync(path,
  fileIo.OpenMode.READ_WRITE | fileIo.OpenMode.CREATE | fileIo.OpenMode.TRUNC);
```

**组合位或时记得 `CREATE`**：只写 `TRUNC` 而文件不存在会失败。

---

## 案例三：`ClickEvent` 没有 `stopPropagation()`

Web 开发者的肌肉记忆：`e.stopPropagation()` 阻止冒泡。
**ArkUI 的 `ClickEvent` 不提供这个方法**（本次 4 处，集中在 3 个 View 组件）。

ArkUI 中 `stopPropagation` 只存在于这三个事件类型：

| 事件类型 | 有 `stopPropagation` |
|---------|---------------------|
| **`ClickEvent`** | ❌ **没有** |
| `TouchEvent` | ✅ 有 |
| `MouseEvent` | ✅ 有 |
| `HoverEvent` | ✅ 有 |

```typescript
// ❌ ClickEvent 上不存在此方法
.onClick((e: ClickEvent) => { e.stopPropagation(); })

// ✅ 方案 A：改用能传播的层级控制 —— 在父容器上处理，不依赖冒泡拦截
// ✅ 方案 B：确实需要拦截时，改用 onTouch / gesture 事件（TouchEvent 有该方法）
```

**架构建议**：与其到处 `stopPropagation`，不如把事件绑到更合适的容器上。
子组件冒泡到父级是 ArkUI 的正常机制，滥用拦截反而让交互逻辑难维护。

### ✅ 实证修法：改用 `onTouch` 阻断（实测可行）

`TouchEvent` 有 `stopPropagation`，所以把 `onClick` 换成 `onTouch` 即可阻断冒泡：

```typescript
// ❌ ClickEvent 上不存在 stopPropagation
.onClick((e: ClickEvent) => { e.stopPropagation(); })

// ✅ 改用 TouchEvent（有点击态/事件时序差异，UI 反馈按 TouchEvent 的 pressed 状态处理）
.onTouch((e: TouchEvent) => { e.stopPropagation(); })
```

**典型场景**：「点弹层内部时别触发外层关闭」——把弹层内容的 `onClick`
换成 `onTouch` + `stopPropagation`，外层的关闭逻辑就不会被触发。

### ❌ 不要用 `HitTestMode.Block`

`HitTestMode.Block` 会**连子元素一起挡掉**，导致弹层内部所有交互失效。
它不是事件冒泡的替代方案。

### 三种方案对比

| 方案 | 效果 | 是否推荐 |
|------|------|---------|
| `onTouch` + `stopPropagation` | 阻断冒泡，子元素正常交互 | ✅ **推荐** |
| `HitTestMode.Block` | 自身+子元素全部不响应 | ❌ 会误伤子元素 |
| 调整事件绑定层级（绑到更合适的容器） | 从结构上避免冒泡 | ✅ 架构更优时优先 |

---

## 案例四：`FormInfo` 没有 `id`，`formId` 在 `RunningFormInfo`

桌面卡片（widget）刷新时需要卡片 ID。`FormInfo` 字段里**没有 `id`**：

`bundleName` `moduleName` `abilityName` `name` `displayName` `displayNameId`
`description` `descriptionId` `type` `jsComponentName` `colorMode` `isDefault`
`updateEnabled` `formVisibleNotify` `scheduledUpdateTime` `formConfigAbility`
`updateDuration` `defaultDimension` `supportDimensions` `isDynamic`
`transparencyEnabled` `supportedShapes`

`formId` 属于 **`RunningFormInfo`**（since 20），且 `updateForm()` 要的就是它：

```typescript
// ❌ getFormsInfo() 返回 FormInfo[]，没有 id
formProvider.getFormsInfo().then((infos: formInfo.FormInfo[]): void => {
  formProvider.updateForm(info.id, binding);   // Property 'id' does not exist
});

// ✅ getPublishedRunningFormInfos() 返回 RunningFormInfo[]，含 formId
formProvider.getPublishedRunningFormInfos()
  .then((infos: formInfo.RunningFormInfo[]): void => {
    for (const info of infos) {
      formProvider.updateForm(info.formId, binding).catch((): void => {});
    }
  })
  .catch((): void => {});
```

**选接口的判据**：
| 需求 | 用哪个 |
|------|--------|
| 卡片**元信息**（名称、尺寸、类型） | `getFormsInfo()` → `FormInfo[]` |
| 卡片**运行实例 ID**（刷新要用） | `getPublishedRunningFormInfos()` → `RunningFormInfo[]`（**since 20**） |
| 按 ID 取单个运行实例 | `getPublishedRunningFormInfoById(formId)` |
| 按 ID 取单个已发布元信息 | `getPublishedFormInfoById(formId)` |

### ⚠️ 逻辑坑：不只是改字段名

`getFormsInfo()` 返回的是卡片的**配置信息**（有多少种卡片模板），
**不是用户实际添加到桌面的实例**。即使强行改字段名，运行时也拿不到正确的实例 ID。

**✅ 推荐做法：在 `onAddForm` 里记录真实 formId**

`FormExtensionAbility` 收到添加事件时，`want.parameters[formInfo.FormParam.IDENTITY_KEY]`
就是该实例的 ID：

```typescript
const IDENTITY_KEY: string = formInfo.FormParam.IDENTITY_KEY;

export default class EntryFormAbility extends FormExtensionAbility {
  private formIds: string[] = [];

  onAddForm(want: Want, formId: number): void {
    // 从 want 里取真实实例 ID
    const params: Record<string, Object> = want.parameters;
    const realFormId: string = params[IDENTITY_KEY] as string;
    this.formIds.push(realFormId);
    // ...业务逻辑
  }

  onRemoveForm(want: Want): void {
    const params: Record<string, Object> = want.parameters;
    const realFormId: string = params[IDENTITY_KEY] as string;
    this.formIds = this.formIds.filter((id: string): boolean => id !== realFormId);
  }

  // 刷新时遍历自己记录的实例列表
  async refreshAll(binding: formBindingData.FormBindingData): Promise<void> {
    for (const id of this.formIds) {
      formProvider.updateForm(id, binding).catch((): void => {});
    }
  }
}
```

`IDENTITY_KEY` 的实际值是 `"ohos.extra.param.key.form_identity"`（since 9），
但**代码里要写 `formInfo.FormParam.IDENTITY_KEY` 常量，不要硬编码字符串**。

> 若 targetSdk ≥ 20，也可用 `getPublishedRunningFormInfos()` 直接拿全部运行实例，
> 省去自行维护列表——但注意它**只返回已添加到桌面的实例**，
> 且 API 版本门槛为 20，低版本需走 `onAddForm` 记录的方式。

---

## 案例五：`userAuth` 旧接口已废弃

旧写法（编译警告里会标 deprecated，且类型对不上）：

```typescript
// ❌ 旧接口：getAuthInstance 单参、on/off/start、回调带双参数
const auth = userAuth.getAuthInstance();
auth.on('result', (result: number, _extra: userAuth.AuthResult) => { ... });
auth.start();
auth.off('result');
```

### ✅ 推荐：`getUserAuthInstance` + `IAuthCallback`（实测修法）

```typescript
const authParam: userAuth.AuthParam = {
  challenge: new Uint8Array([1, 2, 3, 4]),   // 随机挑战值，≤32 字节
  authType: userAuth.UserAuthType.FINGER_PRINT,
  authTrustLevel: userAuth.AuthTrustLevel.ATL2
};
const widgetParam: userAuth.WidgetParam = {
  title: '请验证身份',       // 认证页面标题，不能为空且 ≤500 字符
  subtitle: '解锁应用',
  screenLockDescription: '验证后可解锁'
};

const instance: userAuth.UserAuthInstance = userAuth.getUserAuthInstance(authParam, widgetParam);
const callback: userAuth.IAuthCallback = {
  onResult: (result: userAuth.UserAuthResult): void => {
    // 检查 result.result 判断是否成功
    if (result.result === 0) {
      // 成功：result.token 是认证令牌
    }
  }
};
instance.start(callback);
```

**关键点**：
- 回调是**单参数** `onResult(result: UserAuthResult)`，不是旧的双参数
- `IAuthCallback` 是**接口**，必须用对象字面量实现（符合 `arkts-no-untyped-obj-literals`）
- `AuthParam.challenge` 建议用 crypto framework 生成的随机数，防重放攻击
- `AuthParam` / `WidgetParam` 均有必填字段，实现时按 `.d.ts` 写全

**其他新接口**：`getAuthenticator()`、
`getAuthInstance(challenge, authType, authTrustLevel)`（返回 `AuthInstance`，用 `execute()`）、
`getAvailableStatus()`、`getEnrolledState()`、`getAuthLockState()`。

**注意**：`AuthEvent` / `AuthResultInfo` 标注 `since 9 / deprecated since 11`，
新代码直接用 `UserAuthResult`。

权限：`ohos.permission.ACCESS_BIOMETRIC`（用生物识别时必须声明）。

---

## 案例六：跨类型强转 —— 不要用 `as unknown as`

> ⚠️ **这条特别容易踩**：编译器提示"先转 unknown"是**通用 TS 的建议**，
> 但 ArkTS **禁止显式 `unknown`**（`arkts-no-any-unknown`），
> 照着提示改会引入**新的**编译错误——修了 26 处后才发现。

```typescript
// ❌ 编译器提示转 unknown，但 ArkTS 禁止显式 unknown
const map: Record<string, Object> = dataObject as unknown as Record<string, Object>;
// → 触发 arkts-no-any-unknown

// ❌ 直接转，两类型无索引签名重叠
const map: Record<string, Object> = dataObject as Record<string, Object>;
// → Conversion of type 'DataObject' to type 'Record<string, Object>' may be a mistake
```

### ✅ 正确解法：保留源对象引用，直接读写

`DataObject` 与创建时传入的 `source` 对象**共享字段**，根本不需要类型转换：

```typescript
// ✅ 保留创建时的源对象引用，后续直接读写它的字段
const source: Record<string, Object> = { key: 'value' };
const dataObject: DataObject = distributedDataObject.create(source);

// 需要读写时，直接操作 source
source['key'] = 'newValue';
const value: Object = source['key'];
```

**判据**：
| 情况 | 做法 |
|------|------|
| 源对象可保留引用 | **保留引用直接读写**，不转换（最佳） |
| 两类型结构兼容 | 直接 `as` |
| 两类型无索引签名重叠 | 写显式 interface 承接字段，或改用 `Map` |
| 实在要转 | **不要写 `unknown`**——改用 `Object` 或自定义 interface |

---

## 通用自检清单

写完涉及系统 API 的代码后，逐条对照：

- [ ] 凡是"文件 / 句柄 / 流"操作，句柄类型是什么？查过 `.d.ts` 吗？
- [ ] 凡是枚举值（`OpenMode` / `EventType` / `FormType` / `AuthTrustLevel`），成员名逐字核对过吗？
- [ ] 凡是事件回调，参数类型用的是 ArkUI 实际定义的那个事件类型吗？
- [ ] 凡是 `getXxx()` 返回的对象，字段名逐字核对过 `.d.ts` 吗？**且返回值语义对吗**（配置 vs 实例）？
- [ ] 凡是跨类型强转，两个类型真的重叠吗？**没有用 `as unknown as`**（ArkTS 禁止显式 unknown）。
- [ ] 我是不是在用 **Web / Node.js / Python 的同名 API** 记忆？

---

## 参考

- API 参数与枚举核验见 [07-attribute-params](07-attribute-params.md)
- 废弃接口见 [14-deprecated](14-deprecated.md)
- 模块导入与 kit 速查见 [01-import](01-import.md)
- 离线 API 文档快照见 `harmony-next/references/JsEtsAPIReference/`
