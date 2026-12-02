# 16. ArkTS 语言特有约束（TypeScript  mindset 陷阱）

> **来源**：2026-12-02 一次真实工程（ShiguangDiary）编译失败的 27 处 ERROR 归因，
> 其中约 5 处属于本类：**代码"看起来是合法 TypeScript"，但 ArkTS 编译器有额外规则**。
>
> 与 [15-api-habit-mistakes](15-api-habit-mistakes.md) 的区别：
> 那是**签名对不上**（API 用错），这里是**语法/类型系统更严**（写法本身违规）。

---

## 规则

| 规则 | 说明 | 错误码 |
|------|------|--------|
| **对象字面量必须有显式类型** | 字面量不能直接赋给未标注类型；用 interface 或 `Record<string, T>` | 10605038 |
| **build() 及 itemBuilder 内只能写 UI 组件语法** | 不能声明局部变量、不能用三元 | 10905209 |
| **`Promise<void>` 不能赋给 `void`** | `.then()` 链中要返回 Promise 的那级须标注 `Promise<void>` | 10505001 |
| **实现接口必须包含全部必填字段** | 少一个字段即报错 | 10505001 |
| **强转需类型重叠，且不得用 `unknown` 中转** | ArkTS 禁止显式 `unknown`（`arkts-no-any-unknown`） | 10505001 |

---

## 案例一：`arkts-no-untyped-obj-literals`

普通 TS 里 `const x = { a: 1 }` 随手可写。**ArkTS 禁止**：对象字面量必须对应
一个**显式声明**的 class 或 interface。

```typescript
// ❌ arkts-no-untyped-obj-literals
const cardStorageData: Record<string, string> = {
  'recentTitle': '开始记录生活',
  'recentSummary': '点击下方按钮写下第一篇日记'
};
```

**两种可行修法**（都实测编译通过）：

```typescript
// ✅ 修法 A：显式声明 interface，再用它标注（推荐，字段名有类型保障）
interface WidgetCardStorageData {
  recentTitle: string;
  recentSummary: string;
  recentMood: string;
  streakText: string;
  cardDate: string;
}
const cardStorageData: WidgetCardStorageData = {
  'recentTitle': '开始记录生活',
  'recentSummary': '点击下方按钮写下第一篇日记',
  'recentMood': '✨',
  'streakText': '连续 0 篇',
  'cardDate': ''
};

// ✅ 修法 B：直接标注为 Record<string, string>（值都是同型字符串时最简）
const cardStorageData: Record<string, string> = {
  'recentTitle': '开始记录生活',
  'recentSummary': '点击下方按钮写下第一篇日记'
};
```

> **说明**：`LocalStorage` 构造函数签名是 `constructor(initializingProperties?: Object)`，
> 官方示例用 `Record<string, number>`。**值类型决定用哪种 Record**——
> 值全是字符串就得写 `Record<string, string>`，写成 `Record<string, number>` 会类型不匹配。
> 字段较多或类型不统一时用**修法 A**，字段少且同型时用**修法 B**。

**判断标准**：凡是 `= { ... }` 形式的对象字面量，都要有明确 interface 支撑。

---

## 案例二：`Only UI component syntax can be written here`（10905209）

`build()` 是声明式 UI 描述，只能放 UI 组件语法。但 `ForEach` 的 item 生成函数
内部**也是 UI 描述上下文**，不能写普通语句。

```typescript
// ❌ 10905209：Only UI component syntax can be written here
ForEach(Array.from(this.tagCloud.keys()), (tag: string): void => {
  const count: number = this.tagCloud.get(tag) ?? 0;   // ← 声明 const，UI 语法不接受
  Text(`#${tag} ${count}`)
    .fontSize(count > 2 ? 14 : 12)                     // ← 三元表达式也受限
}, (tag: string): string => `tagcloud-${tag}`)
```

**根因拆解**——这里叠了三个问题：

1. **itemBuilder 内不能声明局部变量**（`const` / `let`）——UI 语法不接受普通语句声明。
   这与 `build()` 内不能声明本地变量是**同一条规则**，只是 ForEach 里更隐蔽。
2. **三元表达式**：`build()` 及其 ForEach 生成函数内禁用 `? :`
3. **空安全与副作用混写**：`Map.get()` 返回 `V | undefined`

**✅ 正确写法**：把计算提到 `@Builder` 或普通方法里，UI 层只消费结果。

```typescript
@Builder
private tagChip(tag: string) {
  Text(this.tagLabel(tag))
    .fontSize(this.tagFontSize(tag))
    .fontColor('#0A59F7')
    .padding({ left: 10, right: 10, top: 6, bottom: 6 })
    .backgroundColor('#E8F0FF')
    .borderRadius(16)
    .margin({ right: 8, bottom: 8 })
    .onClick((): void => { this.searchByTag(tag); })
}

private tagCount(tag: string): number {
  return this.tagCloud.get(tag) ?? 0;
}

private tagLabel(tag: string): string {
  return `#${tag} ${this.tagCount(tag)}`;
}

private tagFontSize(tag: string): number {
  return this.tagCount(tag) > 2 ? 14 : 12;   // 三元在普通方法里是允许的
}
```

**若只想最小改动**，把 `const` 内联进表达式也可以：

```typescript
Text(`#${tag} ${this.tagCloud.get(tag) ?? 0}`)
  .fontSize((this.tagCloud.get(tag) ?? 0) > 2 ? 14 : 12)
```

但**推荐抽成方法**——itemBuilder 内既无声明也无复杂表达式，最不容易踩坑。

**推论**：`build()` 及其 ForEach 生成函数内只写"声明什么、显示什么"，
**任何"算出来"的逻辑都搬出去**。

---

## 案例三：`Promise<void>` 不能赋给 `void`

```typescript
// ❌ 10505001：Type 'Promise<void>' is not assignable to type 'void'
private confirmPin(): void {
  PreferencesUtil.setPin(this.pinInput).then((): Promise<void> => {
    return PreferencesUtil.setLockEnabled(true);      // ← 返回了 Promise
  }).then((): void => {
    this.lockEnabled = true;
    this.showToast('应用锁已开启');
  });
}
```

`.then()` 的回调**被要求返回 `void`**（前一个 `.then` 的链式延续），
但回调体里 `return` 了另一个 `Promise`，于是它的类型变成 `Promise<void>`。

**根因**：`Promise<void>` 与 `void` 在 ArkTS 里**不是同一类型**（TS 侧更宽松）。
链式 `.then()` 中，若某一级需要返回 Promise，该级的返回类型必须标注为 `Promise<void>`。

### ✅ 修法一：把该级返回类型标对（实测修法，改动最小）

```typescript
// ✅ 关键：中间这一级的返回类型标注为 Promise<void>
private confirmPin(): void {
  PreferencesUtil.setPin(this.pinInput)
    .then((): Promise<void> => {
      return PreferencesUtil.setLockEnabled(true);
    })
    .then((): void => {
      this.lockEnabled = true;
      this.showToast('应用锁已开启');
    });
}
```

### ✅ 修法二：改用 `async/await`（链条长时更清晰）

```typescript
private async confirmPin(): Promise<void> {
  if (this.pinInput.length !== 4) {
    this.showToast('请输入 4 位数字密码');
    return;
  }
  await PreferencesUtil.setPin(this.pinInput);
  await PreferencesUtil.setLockEnabled(true);
  this.lockEnabled = true;
  this.isSettingPin = false;
  this.showToast('应用锁已开启');
}
```

**通用规则**：
- `.then()` 链中，**某一级若要返回 Promise，该级返回类型必须写 `Promise<void>`**；
  不返回任何值时才写 `(): void`。
- 异步步骤 ≥3 个时优先 `async/await`，避免链式标注出错。

---

## 案例四：实现接口必须包含全部必填字段

```typescript
// ❌ 10505001：Property 'type' is missing in type
//    '{ title: string; startTime: number; endTime: number; }'
//    but required in type 'Event'
const event: calendarManager.Event = {
  type: calendarManager.EventType.NORMAL,
  title: text,
  startTime: base,
  endTime: base + 60 * 60 * 1000
};
```

这条报错本身指向"字段缺失"，但真正的坑是：**这类系统结构体往往有多个必填字段，
AI 容易漏掉 `type` 这类"看起来可选"的**。

**修法**：查 `.d.ts` 里该 interface 的完整字段列表，把**所有非可选字段**都写上。

```bash
# 提取 interface 的字段与可选性
grep -n -A 40 "interface Event {" <SDK>/default/openharmony/ets/api/@ohos.calendarManager.d.ts
```

**注意**：可选字段在 `.d.ts` 里写作 `field?: type`，必填写作 `field: type`。
只写 `field:` 的才是必填。

---

## 案例五：强转需类型重叠 —— 但**不要用 `unknown` 中转**

```typescript
// ❌ Conversion of type 'DataObject' to type 'Record<string, Object>'
//    may be a mistake because neither type sufficiently overlaps with the other
const map: Record<string, Object> = dataObject as Record<string, Object>;

// ❌ 编译器提示"先转 unknown"——但 ArkTS 禁止显式 unknown！
const map: Record<string, Object> = dataObject as unknown as Record<string, Object>;
// → 触发 arkts-no-any-unknown（这是"修 A 引入 B"的典型）
```

**⚠️ 编译器给出的建议在 ArkTS 里不一定适用。**
"先转 `unknown`" 是通用 TypeScript 的解法，但 ArkTS 有 `arkts-no-any-unknown` 规则，
**禁止显式 `unknown`**。编译器提示与 ArkTS 规则冲突时，**以 ArkTS 规则为准**。

### ✅ 正确解法：保留源对象引用，直接读写

`DataObject` 与创建时传入的 `source` 对象**共享字段**，无需任何类型转换：

```typescript
// ✅ 保留创建时的源对象引用，后续直接读写它的字段
const source: Record<string, Object> = { key: 'value' };
const dataObject: DataObject = distributedDataObject.create(source);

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

**这条的通用教训**：编译器提示的修法**本身可能违反 ArkTS 规则**。
每次按提示改完，**必须重新编译**，看有没有引入新错误码。

---

## 与普通 TypeScript 的差异速查

| 场景 | TypeScript | ArkTS |
|------|-----------|-------|
| `const x = { a: 1 }` | ✅ 直接可写 | ❌ 需显式 interface 支撑 |
| `build()` 里写 `? :` | ✅ | ❌ 禁用 |
| `build()` 里写 `let x = ...` | ✅ | ❌ 禁用 |
| `build()` 里写 `console.info()` | ✅ | ❌ 禁用 |
| 回调 `(): void` 里 `return promise` | ✅ 宽松 | ❌ 类型不匹配 |
| 缺字段的对象字面量 | ✅ 报错但可 `as any` 绕过 | ❌ 报错 |
| 任意类型强转 | ✅ 大多宽松 | ❌ 需类型重叠 |

> **一句话**：ArkTS ≈ TypeScript + 一层"声明式 UI 与显式类型"的额外静态约束。
> 把 TS 当"宽松版本"写，必然踩坑。

---

## 通用自检清单

- [ ] 所有 `= { ... }` 对象字面量都有显式 interface / `Record<string, T>` 支撑
- [ ] `build()` 及 ForEach itemBuilder 内：无 `let`/`const` 声明、无 `? :`、无 `console`、无 `switch`
- [ ] `.then()` 链中要返回 Promise 的那级，返回类型标注为 `Promise<void>`（不是 `void`）
- [ ] 实现系统 interface 时，字段数量与可选性逐字对照过 `.d.ts`
- [ ] 强转没有用 `as unknown as`（ArkTS 禁止显式 unknown）；优先保留源对象引用直接读写
- [ ] 每次按编译器提示改完，**都重新编译确认没引入新错误码**（提示本身可能违反 ArkTS 规则）

---

## 参考

- ArkTS 完整语法规则（83 条 `arkts-*`）见 [00-arkts-syntax](00-arkts-syntax.md)
- build() 约束详解见 [04-build](04-build.md)
- 类型注解与空安全见 [00-arkts-syntax](00-arkts-syntax.md)
- 跨语言 API 误用见 [15-api-habit-mistakes](15-api-habit-mistakes.md)
