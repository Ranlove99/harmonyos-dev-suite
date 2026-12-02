---
name: hmos-arkui-develop-skill
description: REQUIRED before writing the first .ets file of a session. Fatal gotchas list + API quick-reference for HarmonyOS ArkTS/ArkUI development. Load this skill when writing or modifying .ets files, porting TypeScript to ArkTS, or building any ArkUI page, component, layout, navigation, dialog, state-driven UI, or animation. Covers ArkTS linter rules, forbidden syntax, null safety, struct/@Component constraints, V1/V2 state management, rendering control, API parameter correctness, cross-language API habit mistakes (Node.js/Web signatures that differ in HarmonyOS), and UI quality. Triggers — .ets, ArkTS, ArkUI, HarmonyOS, struct, @Component, TS-to-ArkTS migration, ArkUI build error, runtime crash, fileIo openSync, FormInfo, userAuth, ClickEvent, OpenMode.
---

# ArkTS/ArkUI 编码约束

为 agent 写 ArkTS/ArkUI 代码提供致命陷阱清单和准确的 API 参考入口。

## API 和约束查表优先

1. **写任何组件前，必须同时查两类文件**：
   - **API 签名**：在 `r/quick-apis/_index.md` 定位组件所在文件，用 Grep 取卡片（勿整读大文件）。签名必须照搬，不得凭记忆改写、增减参数或改变参数类型
   - **约束规则**：在 `r/quick-rules/_index.md` 按任务特征查对应规则文件，提前预防错误
2. **组件→规则文件交叉索引**（写某组件时，必查对应的规则文件）：

| 写这些组件/功能时 | 必查 API 文件 | 必查规则文件 |
|---|---|---|
| List / Grid / WaterFlow / Tabs / Scroll | 01-layout | 12-layout（子组件约束）+ 06-rendering（ForEach/LazyForEach/Repeat） |
| Navigation / NavDestination | 12-navigation | 08-navigation（路由栈、pushPath param） |
| @State/@Link/@Prop/@Local/@Param 等 | 08-state-decorators | 05-state（V1/V2 混用、@Builder 传参、@ObjectLink 限制） |
| Button / Text / Image / TextInput | 02-basic-components | 07-attribute-params（臆造 API 清单） |
| DatePicker / TimePicker / TextPicker | 04-selectors | 07-attribute-params（构造参数字段名高发错） |
| AlertDialog / ActionSheet / bindSheet | 11-dialog-menu | 09-dialog（堆叠规则） |
| animateTo / transition | 09-animation | 07-attribute-params（curve 必须枚举等） |
| 手势 / 拖拽 | 10-gesture | 11-extension（手势绑定、拖拽冲突） |
| import / router / promptAction | — | 01-import（kit 路径）+ 02-uicontext（全局接口替换） |
| **文件 / 句柄 / 沙箱读写** | — | **15-api-habit-mistakes**（openSync 返回 File 非数字 fd、OpenMode.TRUNC） |
| **桌面卡片 / widget** | — | **15-api-habit-mistakes**（FormInfo 无 id、formId 在 RunningFormInfo） |
| **生物识别 / 权限认证** | — | **15-api-habit-mistakes**（userAuth 新旧两套接口） |
| **写 build() / 对象字面量** | — | **16-arkts-language-constraints**（10905209、arkts-no-untyped-obj-literals） |

## 系统 API 签名必须查本地声明，禁止凭跨语言记忆

> 2026-12-02 实测：一次真实工程 27 处编译 ERROR，**16 处**是把 Node.js / Web / Python 的
> 同名 API 习惯直接搬到鸿蒙导致的**签名错配**，且呈"同一类反复错"（9 处 openSync、
> 3 处 TRUNCATE、4 处 stopPropagation）——这是记忆模板被复用，不是手滑。

**查声明文件的位置**：
- 通用 API：`<SDK>/default/openharmony/ets/api/*.d.ts`
- **UI 组件与事件类型**：`<SDK>/default/openharmony/ets/component/common.d.ts`
- **kit 聚合声明（决定 `xxx` 实际指向谁）**：`<SDK>/default/openharmony/ets/kits/@kit.*.d.ts`

**`kit` 聚合声明是判定真实签名的关键**——同名导出在不同 kit 里可能指向不同模块。
只 grep 单个模块文件会得出错误结论（`fileio.openSync` 返回 number，
但 `@kit.CoreFileKit` 的 `fileIo` 实际来自 `@ohos.file.fs`，返回 `File`）。

```bash
grep -n "import fileIo" <SDK>/default/openharmony/ets/kits/@kit.CoreFileKit.d.ts
```

**六个高频签名错配**（详见 `r/quick-rules/15-api-habit-mistakes.md`）：

| ❌ 凭记忆写的 | ✅ 实际签名（实测） |
|---|---|
| `let fd: number = fileIo.openSync(...)` | 返回 **`File` 对象**，句柄取 `file.fd`；`closeSync(file)` 收对象不收 fd |
| `fileIo.OpenMode.TRUNCATE` | 枚举成员是 **`TRUNC`**（0o1000） |
| `e.stopPropagation()` on `ClickEvent` | **`ClickEvent` 无此方法**；改用 `.onTouch((e: TouchEvent) => e.stopPropagation())` |
| `formInfo.id` / `formInfo.formId` | `FormInfo` **两者都没有**；实例 ID 从 `onAddForm` 的 `want.parameters[formInfo.FormParam.IDENTITY_KEY]` 取 |
| `userAuth.getAuthInstance()` 单参 + `on/off/start` | 旧接口已废弃；用 `getUserAuthInstance(AuthParam, WidgetParam)` + `IAuthCallback.onResult(result: UserAuthResult)` |
| `dataObject as unknown as Record<string, Object>` | **ArkTS 禁止显式 `unknown`**（`arkts-no-any-unknown`）；改为保留创建时的 `source` 引用直接读写 |

**ArkTS 比 TypeScript 更严**（详见 `r/quick-rules/16-arkts-language-constraints.md`）：
对象字面量需显式 interface 或 `Record<string, T>` 支撑（`arkts-no-untyped-obj-literals`）、
`build()` 及 ForEach itemBuilder 内只能写 UI 组件语法（**10905209**）、
`.then()` 链中要返回 Promise 的那级须标注 `Promise<void>`。

> ⚠️ **编译器提示的修法本身可能违反 ArkTS 规则**（`as unknown as` 就是实例）。
> 每次按提示改完**必须重新编译**，确认没引入新的错误码。

## 高频错误及约束

### ArkTS 语法

1. 不使用 any/unknown 类型、以及...解构赋值
2. 从回调 / Map.get / Array.find / 可选属性取值时做空安全处理（`??` 默认值或判空）
3. 函数与箭头函数参数必须显式标注类型；泛型函数调用必须显式指定类型参数——`arr.map(x => x.id)` ❌、`arr.map((x: Item): string => x.id)` ✅；`new Map()` ❌、`new Map<string, number>()` ✅；`arr.find(x => x.id === 1)` ❌、`arr.find((x: Item): boolean => x.id === 1)` ✅（依赖推断会报 `arkts-no-any-unknown` 或 `arkts-no-inferred-generic-params`）

### 命名与作用域

4. ArkTS 不支持声明合并（arkts-no-decl-merging），同一项目中不同文件的顶层 interface/class/struct 名不能重复，也不能与系统组件/全局类型重名——自定义名称一律加业务前缀
    - WRONG: 文件A声明 `interface Item`，文件B也声明 `interface Item`
    - RIGHT: 文件A用 `interface CartItem`，文件B用 `interface OrderItem`，按业务语义区分命名
5. 变量名/参数名/方法名避开框架保留字（如 `builder`/`create`/`value`），否则报 `arkts-unique-names` 或 `10505001`——见 `r/quick-rules/03-component.md` 保留字全表
6. **@State/@Prop/@Local 等成员名禁止与链式方法重名**——`value`/`width`/`height`/`margin`/`padding`/`offset`/`position`/`border`/`backgroundColor`/`opacity`/`visibility`/`scale`/`rotate`/`size`/`direction`/`enabled`/`zIndex`/`layoutWeight`/`alignItems`/`justifyContent`/`alignContent` 等通用属性名均为禁区 → **10505001**。用业务前缀消歧义：`currentValue` 而非 `value`

### build() 与组件结构

7. @Entry 根节点必须是单个容器组件（Column/Row/Stack 等）；@Component 根节点可为非容器，但必须是唯一节点，但 **`ForEach` 仍不可作为根节点**
8. build() 中不声明本地变量、不用 console、不直接改变状态变量
9. ForEach / LazyForEach / Repeat 必须显式提供 key（用业务 ID 不用索引）；省略时 ForEach 默认 `JSON.stringify`（bigint/循环引用会 jscrash），Repeat 生成随机值（每次更新全量重建）
10. `@Entry` 不能用 `@ObjectLink`，必须抽子组件
11. **Button('label') 与子组件互斥**——`Button('OK') { Text('x') }` ❌ → **10905202**；`Button('OK')` ✅ 或 `Button() { Text('x') }` ✅
12. **@Builder 返回 void，调用处不可链式**——`myBuilder().onClick(...)` ❌
13. **嵌套 ForEach 参数名必须不同**——外层 `row` 内层 `cell`，不用 `item`/`item`

### 状态管理

14. V1/V2 状态管理不混用——@Component 内只能用 @State/@Prop/@Link/@Provide/@Consume/@Watch/@ObjectLink/@Observed；@ComponentV2 内只能用 @Local/@Param/@Provider/@Consumer/@Monitor/@Computed/@ObservedV2/@Trace；AppStorageV2/PersistenceV2 只能在@ComponentV2 内使用；@Link/@ObjectLink 不本地初始化（值从父组件传入）
15. `@State` 只代理第一层；嵌套属性变化不刷新，需 `@Observed` 类 + 子组件 `@ObjectLink` 逐层代理
16. `@Builder` 按引用传递：形参用 `$$: InterfaceType` 接收，调用时传单参数对象字面量 `myBuilder({ key: this.val })`；多参数不刷新；@Builder 方法定义在 build() 之前；参数类型必须用显式声明的 interface/class，禁止内联对象字面量类型 → **10605040**
17. **@Param 只读**——`this.x = ...` 在 @ComponentV2 内报 `Cannot assign to 'x' because it is a read-only property`；@Local 只能内部初始化，调用处传值不生效
18. **@ObjectLink 禁止整体赋值**——`this.objLink = new Info()` ❌，只能改属性

### 布局与渲染

19. 部分容器组件内部只允许放对应的子组件，如`List与ListItem、Grid与GridItem`等
20. `ForEach`/`LazyForEach`/`Repeat` **不是真实组件**，返回的 `ForEachAttribute` 等不支持 `.layoutWeight()`/`.width()` 等通用布局属性
21. Repeat (V2)设置了virtualScroll懒加载情况下仅 `@ComponentV2` 内可用
22. **Repeat 的 cachedCount 放滚动容器上**——`Repeat(arr).cachedCount(3)` ❌ → **10505001**；`List() { Repeat(arr) }.cachedCount(3)` ✅
23. **LazyForEach 的 dataSource 不可重新赋值**，修改数据后必须通过 DataChangeListener 通知更新

### API 参数（编译必挂高频）

24. 传给组件构造/API 的对象字面量，字段名与 Options 类型逐字一致
25. 回调参数类型用编译器声明的联合类型，不自行收窄（如 `onChange(index: number)` → 实际签名是 `onChange(index: number | string)`）
26. **构造参数字段名不能凭记忆编造**——实测高发：`TimePicker({ useMilitaryTime: true })` ❌（useMilitaryTime 是 TimePickerDialog 的字段）；`Tabs(this.tabsController)` ❌（构造参数是 `{ controller: ... }`）；`MenuItem({ value: '复制', icon: $r(...) })` ❌（正确字段是 content + startIcon）；`Shape({ viewPort: {...} })` ❌（viewPort 是链式方法）；`PersistentStorage.persistProps([{ key: 'k', default: 'v' }])` ❌（正确字段是 defaultValue）

### 跨语言习惯误用（2026-12-02 实测高频，见 15-api-habit-mistakes）

27. **文件句柄是 `File` 对象不是数字**——`fileIo.openSync()` 返回 `File`，句柄取 `file.fd`，`closeSync(file)` 收对象不收 fd。误写成 `let fd: number = ...` → **10505001**（9 处高发）
28. **`OpenMode.TRUNC` 不是 `TRUNCATE`**——枚举成员逐字核对（TRUNC=0o1000，另有 READ_ONLY/WRITE_ONLY/READ_WRITE/CREATE/APPEND/NONBLOCK/DIR/NOFOLLOW/SYNC）
29. **`ClickEvent` 没有 `stopPropagation()`**——Web 肌肉记忆误用。改用 `.onTouch((e: TouchEvent) => e.stopPropagation())`；**不要用 `HitTestMode.Block`**（会连子元素一起挡掉）
30. **取结构体字段前先确认字段真实存在**——`FormInfo` 既无 `id` 也无 `formId`；实例 ID 从 `onAddForm` 的 `want.parameters[formInfo.FormParam.IDENTITY_KEY]` 取（`getFormsInfo()` 返回的是卡片**配置**不是实例）
31. **废弃 API 有新替代**——`userAuth` 旧 `getAuthInstance()`/`on`/`off`/`start` 已废弃，改用 `getUserAuthInstance(AuthParam, WidgetParam)` + `IAuthCallback.onResult(result: UserAuthResult)` 单参数回调
32. **同名 API 在不同 kit 里可能指向不同模块**——`@kit.CoreFileKit` 的 `fileIo` 来自 `@ohos.file.fs`（新），而 `@ohos.fileio` 是旧模块，`openSync` 返回类型相反。查证：`grep -n "import fileIo" <SDK>/default/openharmony/ets/kits/@kit.CoreFileKit.d.ts`

### ArkTS 特有约束（比 TS 更严，见 16-arkts-language-constraints）

33. **对象字面量需显式类型支撑**——用 interface 或 `Record<string, T>`（值类型要匹配，字符串值不能用 `Record<string, number>`）→ **10605038 arkts-no-untyped-obj-literals**
34. **`build()` 及 ForEach itemBuilder 内只能写 UI 组件语法**——不能声明 `let`/`const`、不能用三元 → **10905209**。计算逻辑全部搬到 @Builder 或普通方法
35. **`.then()` 链中要返回 Promise 的那级，返回类型标 `Promise<void>`**——标 `void` 会报 `Promise<void>` 不能赋给 `void`。链条长时改用 `async/await`
36. **实现系统 interface 要写全必填字段**——`.d.ts` 里 `field:` 是必填、`field?:` 是可选，别漏 `type` 这类"看起来可选"的
37. **强转不要用 `as unknown as`**——ArkTS 禁止显式 `unknown`（`arkts-no-any-unknown`）；改为保留创建时的源对象引用直接读写
38. **按编译器提示改完必须重新编译**——提示本身可能违反 ArkTS 规则（`as unknown as` 即实例），别信提示就收工

详细规则文件索引见 `r/quick-rules/_index.md`。
