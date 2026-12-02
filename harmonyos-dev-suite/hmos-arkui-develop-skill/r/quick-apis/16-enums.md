## 16. 枚举类型速查


> **组件索引**：`布局`、`组件`、`手势`、`动画`、`效果`
>
> **数据来源**：下表已按本机 SDK `default/openharmony/ets/component/*.d.ts` 实测校正（HarmonyOS API 26）。
> ArkUI 枚举**成员大小写极不统一**（同一枚举里既有 `Center` 又有 `JUSTIFY`），大小写写错即 `10505001 ArkTS Compiler Error`。
> 编译器提示 "Did you mean 'XXX'?" 时，以提示的全大写名为准；本表与 SDK 冲突时以 SDK 为准。

### 布局

| 枚举 | 值 | API |
|------|----|----|
| Alignment | TopStart(0), Top(1), TopEnd(2), Start(3), Center(4), End(5), BottomStart(6), Bottom(7), BottomEnd(8) | 7 |
| FlexAlign | Start(0), Center(1), End(2), SpaceBetween(3), SpaceAround(4), SpaceEvenly(5) | 7 |
| FlexDirection | Row(0), Column(1), RowReverse(2), ColumnReverse(3) | 7 |
| FlexWrap | NoWrap(0), Wrap(1), WrapReverse(2) | 7 |
| ItemAlign | Auto(0), Start(1), Center(2), End(3), Baseline(4), Stretch(5) | 7 |
| VerticalAlign | Top(0), Center(1), Bottom(2) | 7 |
| HorizontalAlign | Start(0), Center(1), End(2) | 7 |
| Axis | Vertical(0), Horizontal(1) | 7 |
| Direction | Ltr(0), Rtl(1), Auto(2) | 7 |
| ScrollDirection | Vertical(0), Horizontal(1), Free(2)【deprecated 9】, None(3), **FREE(4)** | 7/20 |
| EdgeEffect | Spring(0), Fade(1), None(2) | 7 |
| BarState | Off(0), Auto(1), On(2) | 7 |

### 组件

| 枚举 | 值 | API |
|------|----|----|
| ButtonType | **Capsule(0), Circle(1), Normal(2)**, ROUNDED_RECTANGLE(3) | 7/15 |
| ImageFit | Contain(0), Cover(1), Auto(2), Fill(3), ScaleDown(4), None(5)；15+ 新增 TOP_START(7)…BOTTOM_END(15), MATRIX(16) | 7/15 |
| **ImageRenderMode** | **Original(0), Template(1)** | 7 |
| InputType | Normal(0), Number(1), PhoneNumber(2), Email(3), Password(4), NUMBER_PASSWORD(8), USER_NAME(10), NEW_PASSWORD(11), NUMBER_DECIMAL(12), URL(13), ONE_TIME_CODE(14) | 7 |
| SliderStyle | OutSet(0), InSet(1), NONE(2) | 7 |
| ToggleType | Checkbox(0), Switch(1), Button(2) | 7 |
| ProgressType | Linear(0), Ring(1), Eclipse(2), ScaleRing(3), Capsule(4) | 7 |
| **DataPanelType** | **Line(0), Circle(1)**（顺序是 Line 在前） | 8 |
| TextAlign | **Center(0), Start(1), End(2), JUSTIFY(3)**, LEFT(4), RIGHT(5) | 7/10 |
| TextOverflow | None(0), Clip(1), Ellipsis(2), **MARQUEE(3)** | 7/10 |
| FontWeight | Lighter(0), Normal(1), Regular(2), Medium(3), Bold(4), Bolder(5) | 7 |
| FontStyle | Normal(0), Italic(1) | 7 |
| TextDecorationType | None(0), Underline(1), Overline(2), LineThrough(3) | 7 |
| LineCapStyle | Butt(0), Round(1), Square(2) | 7 |
| Visibility | Visible(0), Hidden(1), None(2) | 7 |
| CopyOptions | None(0), InApp(1), LocalDevice(2), **CROSS_DEVICE(3)**【deprecated 12】 | 9 |
| EnterKeyType | **Go(2), Search(3), Send(4), Next(5), Done(6)**, PREVIOUS(7), NEW_LINE(8) | 7/11 |
| PanelType | Minibar(0), Foldable(1), Temporary(2), CUSTOM(3) | 7 |
| BarMode | Scrollable(0), Fixed(1) | 7 |
| BarPosition | Start(0), End(1) | 7 |
| NavigationMode | Stack(0), Split(1), Auto(2), AUTO_WITH_ASPECT_RATIO(3) | 9 |
| EllipsisMode | **START(0), CENTER(1), END(2)**, MULTILINE_START(3), MULTILINE_CENTER(4) | 11/24 |
| WordBreak | NORMAL(0), BREAK_ALL(1), BREAK_WORD(2), HYPHENATION(3) | 11/12 |

> **枚举名易错提示：**
> - 属性名是 `.renderMode()`，枚举是 `ImageRenderMode`（不是 ImageRenderingMode）
> - DataPanelType 成员是 `Line/Circle`（不是 Close/Ring），且 **Line=0、Circle=1**
> - **`StickyStyle`（List 用）** vs **`Sticky`（ListItem 用）** 是两个不同枚举：`List.sticky(StickyStyle.Header)`、`ListItem.sticky(Sticky.None)`。**别混用**——`StickyStyle` 真实存在（Header=0/Normal=1），勿再误记为"不存在"。
> - `TextInputStyle` 无 `Normal` 值，不要使用 `.style(TextInputStyle.Normal)`
> - `GradientDirection` 无 `BottomRight`，可用：Top, Bottom, Left, Right, TopLeft, TopRight, BottomLeft
> - **两端对齐是 `TextAlign.JUSTIFY`（全大写）**，`TextAlign.Justify` / `.Justify` 编译报错。同枚举内 `Center/Start/End` 却是首字母大写，别按"整组统一"去推。
> - **截断跑马灯是 `TextOverflow.MARQUEE`（全大写）**，不是 `Marquee`。
> - `EllipsisMode` 只有 `START/CENTER/END`（+ 24 起的 `MULTILINE_START/MULTILINE_CENTER`），**没有 `HEAD`/`TAIL`**。
> - `ButtonType.Capsule=0`、`Normal=2`；按"Normal 排第一"的数序写会拿到错误的按钮形态。
> - `CopyOptions.CROSS_DEVICE` 是全大写且已 deprecated（12）；跨设备粘贴请用 `LocalDevice`。

### 手势

| 枚举 | 值 | API |
|------|----|----|
| GestureMode | Sequence(0), Parallel(1), Exclusive(2) | 7 |
| PanDirection | None(0), Horizontal(1), Left(2), Right(3), Vertical(4), Up(5), Down(6), All(7) | 7 |
| SwipeDirection | None(0), Horizontal(1), Vertical(2), All(3) | 8 |
| TouchType | Down(0), Up(1), Move(2), Cancel(3), HOVER_ENTER(9), HOVER_MOVE(10), HOVER_EXIT(11), HOVER_CANCEL(12) | 7 |

### 动画

| 枚举 | 值 | API |
|------|----|----|
| AnimationStatus | Initial(0), Running(1), Paused(2), Stopped(3) | 7 |
| PlayMode | Normal(0), Reverse(1), Alternate(2), AlternateReverse(3) | 7 |
| FillMode | None(0), Forwards(1), Backwards(2), Both(3) | 7 |
| Curve | Linear(0), Ease(1), EaseIn(2), EaseOut(3), EaseInOut(4), FastOutSlowIn(5), LinearOutSlowIn(6), FastOutLinearIn(7), ExtremeDeceleration(8), Sharp(9), Rhythm(10), Smooth(11), Friction(12) | 7 |

### 颜色

| 颜色 | 值 | 说明 |
|------|----|------|
| Color.Black | `#000000` | 黑色 |
| Color.Blue | `#0000FF` | 蓝色 |
| Color.Brown | `#A52A2A` | 棕色 |
| Color.Gray | `#808080` | 灰色 |
| Color.Green | `#008000` | 绿色 |
| Color.Orange | `#FFA500` | 橙色 |
| Color.Pink | `#FFC0CB` | 粉色 |
| Color.Red | `#FF0000` | 红色 |
| Color.White | `#FFFFFF` | 白色 |
| Color.Yellow | `#FFFF00` | 黄色 |
| Color.Transparent | `#00000000` | 透明 |

**❌ 不存在的 Color 值（AI 常误用）：**

| 无效名 | 替代 |
|--------|------|
| Color.Purple | Color.Pink 或 hex `'#800080'` |
| Color.Indigo | Color.Brown 或 hex `'#4B0082'` |
| Color.Spring | 不存在，用 `Color.Green` 或 hex |
| Color.Cyan | 不存在，用 hex `'#00FFFF'` |
| Color.Magenta | 不存在，用 hex `'#FF00FF'` |
| Color.Lime | 不存在，用 hex `'#00FF00'` |
| Color.Teal | 不存在，用 hex `'#008080'` |
| Color.Violet | 不存在，用 hex `'#EE82EE'` |
| Color.Aqua | 不存在，用 hex `'#00FFFF'` |
| Color.Navy | 不存在，用 hex `'#000080'` |
| Color.Maroon | 不存在，用 hex `'#800000'` |
| Color.Silver | 不存在，用 Color.Gray 或 hex |
| Color.Azure | 不存在，用 hex |
| Color.Beige | 不存在，用 hex |
| Color.Coral | 不存在，用 hex |
| Color.Gold | 不存在，用 hex |
| Color.Lavender | 不存在，用 hex |
| Color.Turquoise | 不存在，用 hex |

### 效果

| 枚举 | 值 | API |
|------|----|----|
| BlurStyle | Thin(0), Regular(1), Thick(2), BACKGROUND_THIN(3), BACKGROUND_REGULAR(4), BACKGROUND_THICK(5), BACKGROUND_ULTRA_THICK(6), NONE(7), COMPONENT_ULTRA_THIN(8), COMPONENT_THIN(9), COMPONENT_REGULAR(10), COMPONENT_THICK(11), COMPONENT_ULTRA_THICK(12) | 9 |
| RefreshStatus | Inactive(0), Drag(1), OverDrag(2), Refresh(3), Done(4) | 8 |
| ModalTransition | DEFAULT(0), NONE(1), ALPHA(2)（**无 FULL/FULLSCREEN**） | 10 |
| ImageRepeat | NoRepeat(0), X(1), Y(2), XY(3) | 7 |
| HoverEffect | Auto(0), Scale(1), Highlight(2), None(3) | 8 |
| HitTestMode | Default(0), Block(1), Transparent(2), None(3), BLOCK_HIERARCHY(4), BLOCK_DESCENDANTS(5) | 9/20 |
| RenderFit | **CENTER(0), TOP(1), BOTTOM(2), LEFT(3), RIGHT(4), TOP_LEFT(5), TOP_RIGHT(6), BOTTOM_LEFT(7), BOTTOM_RIGHT(8)**, RESIZE_FILL(9)…RESIZE_COVER_BOTTOM_RIGHT(15) | 10 |
| BorderStyle | Dotted(0), Dashed(1), Solid(2) | 7 |
| SafeAreaType | SYSTEM(0), CUTOUT(1), KEYBOARD(2) | 10 |
| KeyboardAvoidMode | **DEFAULT(0), NONE(1)**（**无 OFFSET/RESIZE/RESIZE_ONLY**） | 12 |
