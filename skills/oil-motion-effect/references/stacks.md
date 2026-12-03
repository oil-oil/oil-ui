# 各技术栈落地

主入口：[SKILL.md](../SKILL.md)。效果库（[patterns.md](patterns.md)）里的卡片默认是 CSS/JS 写法，迁到其他栈时数值不变，只换写法。非网页平台不能用 `motion_check.mjs`，改为录屏后逐帧看。

## 目录

- [原生 CSS/JS](#原生-cssjs)
- [Tailwind](#tailwind)
- [React（Motion）](#reactmotion)
- [Vue](#vue)
- [Svelte](#svelte)
- [GSAP](#gsap)
- [React Native](#react-native)
- [SwiftUI](#swiftui)
- [UIKit](#uikit)
- [Jetpack Compose](#jetpack-compose)
- [Flutter](#flutter)
- [触觉与声音](#触觉与声音)

## 原生 CSS/JS

1. **手感变量放哪里**：跑 `node scripts/spring.mjs --tokens --format css`，把 `:root` 变量写进全局样式入口（如 `styles/tokens.css` 或 `app.css`）。
2. **进场与离场**：不用 `display: none` 硬切；常驻节点用 `visibility` + `opacity` + `translate/scale`，卸载节点用 `@starting-style` 或 `el.animate()` 播完再 `remove()`。
   ```css
   .pop { opacity: 0; scale: 0.96; translate: 0 -4px; visibility: hidden; transition: opacity 130ms var(--ease-exit), scale 130ms var(--ease-exit), translate 130ms var(--ease-exit), visibility 0s 130ms; }
   .pop[data-open="true"] { opacity: 1; scale: 1; translate: 0 0; visibility: visible; transition: opacity 200ms var(--ease-out), scale var(--spring-glide-duration) var(--spring-glide), translate var(--spring-glide-duration) var(--spring-glide); }
   ```
3. **共享元素/一镜到底**：同页状态切换用 `document.startViewTransition()`，配对元素设同一个 `view-transition-name`。
   ```js
   card.style.viewTransitionName = 'hero-card';
   document.startViewTransition(() => openDetail(card.dataset.id));
   ```
4. **减少动态效果怎么读**：CSS 用 `@media (prefers-reduced-motion: reduce)` 去掉位移与缩放；JS 读 `matchMedia('(prefers-reduced-motion: reduce)').matches`。
   ```js
   const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
   ```

## Tailwind

1. **手感变量放哪里**：跑 `node scripts/spring.mjs --tokens --format tailwind`，v4 写进全局 CSS 的 `@theme` 块，v3 写进 `tailwind.config.js` 的 `theme.extend.transitionTimingFunction`。
   ```css
   @theme {
     --ease-spring-snap: linear(0, 0.0543, 0.1756, 0.3201, 0.4626, 0.59, 0.697, 0.7828, 0.8491, 0.8987, 0.9346, 0.9598, 0.977, 0.9883, 1);
     --ease-out: cubic-bezier(0.23, 1, 0.32, 1);
     --ease-exit: cubic-bezier(0.55, 0, 1, 0.45);
   }
   ```
2. **进场与离场**：只列会变的属性（不用 `transition-all`），进场与离场分写时长和曲线。
   ```html
   <div class="origin-top-left data-[open=true]:opacity-100 data-[open=true]:scale-100 data-[open=true]:translate-y-0 data-[open=true]:duration-200 data-[open=true]:ease-out opacity-0 scale-96 -translate-y-1 transition-[opacity,scale,translate] duration-[130ms] ease-exit"></div>
   ```
3. **共享元素/一镜到底**：给配对节点绑 `[view-transition-name:card-thumb]`，在切换回调外包一层 `document.startViewTransition()`。
   ```html
   <img class="[view-transition-name:product-hero] rounded-xl" src="/cover.jpg" alt="" />
   ```
4. **减少动态效果怎么读**：直接加 `motion-reduce:transition-none motion-reduce:transform-none`，或只保留透明度过渡 `motion-reduce:transition-opacity`。
   ```html
   <button class="active:scale-97 transition-[scale] ease-spring-snap duration-[229ms] motion-reduce:scale-100 motion-reduce:transition-none">保存</button>
   ```

## React（Motion）

1. **手感变量放哪里**：跑 `node scripts/spring.mjs --tokens --format motion`，存进 `src/lib/motion.ts` 统一导出 `springs` 与 `easings`。照抄输出的刚度和阻尼，不要改写成 `visualDuration` + `bounce`：Motion 对 `visualDuration` 另有一套换算，同样的数字会比其他栈慢一截。
   ```ts
   export const springs = {
     snap: { type: "spring" as const, stiffness: 503.6, damping: 39.49, mass: 1 },
     glide: { type: "spring" as const, stiffness: 223.8, damping: 29.92, mass: 1 },
   };
   ```
2. **进场与离场**：用 `<AnimatePresence>` 包住条件渲染节点，离场在 `exit` 里单独设更短的加速过渡。
   ```tsx
   <AnimatePresence>
     {open && (
       <motion.div
         initial={{ opacity: 0, scale: 0.96, y: -4 }}
         animate={{ opacity: 1, scale: 1, y: 0, transition: springs.glide }}
         exit={{ opacity: 0, scale: 0.96, y: -4, transition: { duration: 0.13, ease: [0.55, 0, 1, 0.45] } }}
       />
     )}
   </AnimatePresence>
   ```
3. **共享元素/一镜到底**：两处组件给同一个 `layoutId`，配 `transition={springs.snap}`（小滑块）或 `springs.flow`（卡片展开）。
   ```tsx
   {selected && <motion.span layoutId="tab-pill" className="pill" transition={springs.snap} />}
   ```
4. **减少动态效果怎么读**：顶层包 `<MotionConfig reducedMotion="user">`，或在组件里调 `useReducedMotion()` 把位移与缩放归零。
   ```tsx
   const reduced = useReducedMotion();
   ```

## Vue

1. **手感变量放哪里**：跑 `node scripts/spring.mjs --tokens --format css`，写进 `src/assets/tokens.css` 并在 `main.ts` 引入。
2. **进场与离场**：用内置 `<Transition>`，把进入（`*-enter-active`）和离开（`*-leave-active`）分成两套曲线和时长。
   ```vue
   <Transition name="pop">
     <div v-if="open" class="panel" />
   </Transition>
   <style scoped>
   .pop-enter-active { transition: opacity 200ms var(--ease-out), transform var(--spring-glide-duration) var(--spring-glide); }
   .pop-leave-active { transition: opacity 130ms var(--ease-exit), transform 130ms var(--ease-exit); }
   .pop-enter-from, .pop-leave-to { opacity: 0; transform: translateY(-4px) scale(0.96); }
   </style>
   ```
3. **共享元素/一镜到底**：同列表重排用 `<TransitionGroup>` 在 `*-move` 上挂 `--spring-glide`；跨视图切换在 `router.beforeResolve` 里包 `document.startViewTransition()`。
   ```css
   .list-move { transition: transform var(--spring-glide-duration) var(--spring-glide); }
   ```
4. **减少动态效果怎么读**：CSS 用 `@media (prefers-reduced-motion: reduce)`；脚本里用 `usePreferredReducedMotion()`（VueUse）或 `matchMedia`。
   ```ts
   const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
   ```

## Svelte

1. **手感变量放哪里**：跑 `node scripts/spring.mjs --tokens --format css` 写进 `src/app.css`；用 `svelte/motion` 时把预设的 `stiffness/damping` 存进 `src/lib/springs.ts`。
2. **进场与离场**：进场和离场拆成 `in:` 与 `out:`，离场时长设为进场的 60–70%。
   ```svelte
   {#if open}
     <div in:fly={{ y: -4, duration: 200 }} out:fly={{ y: -4, duration: 130 }} />
   {/if}
   ```
3. **共享元素/一镜到底**：用 `svelte/transition` 的 `crossfade` 配对 `in:receive` 与 `out:send`，或直接调 View Transitions API。
   ```svelte
   <div in:receive={{ key: item.id }} out:send={{ key: item.id }} />
   ```
4. **减少动态效果怎么读**：读 `matchMedia('(prefers-reduced-motion: reduce)')`，开启时把 `fly/scale` 的位移参数设为 `0`、只保留 `fade`。
   ```ts
   export const reduced = typeof window !== 'undefined' && matchMedia('(prefers-reduced-motion: reduce)').matches;
   ```

## GSAP

1. **手感变量放哪里**：跑 `node scripts/spring.mjs --tokens --format gsap`，把采样点与 `CustomEase.create(...)` 写进 `src/lib/gsap-springs.ts`（需注册 `gsap/CustomEase`；不装插件时用 CSS `linear()` 过渡）。
   ```ts
   import gsap from "gsap";
   import { CustomEase } from "gsap/CustomEase";
   gsap.registerPlugin(CustomEase);
   ```
2. **进场与离场**：进场用 `spring-glide`，离场用 `power2.in` 且时长缩短，动手前先 `overwrite: "auto"` 保证能中途打断。
   ```ts
   gsap.to(panel, { autoAlpha: open ? 1 : 0, y: open ? 0 : -4, scale: open ? 1 : 0.96, duration: open ? 0.497 : 0.13, ease: open ? "spring-glide" : "power2.in", overwrite: "auto" });
   ```
3. **共享元素/一镜到底**：用 `gsap/Flip` 先 `Flip.getState(targets)`，改完 DOM 后 `Flip.from(state, { duration: 0.497, ease: "spring-glide" })`。
   ```ts
   const state = Flip.getState(".card");
   mountDetail();
   Flip.from(state, { duration: 0.497, ease: "spring-glide" });
   ```
4. **减少动态效果怎么读**：用 `gsap.matchMedia()` 区分正常与 `reduce` 分支。
   ```ts
   gsap.matchMedia().add("(prefers-reduced-motion: reduce)", () => { gsap.globalTimeline.timeScale(1000); });
   ```

## React Native

1. **手感变量放哪里**：跑 `node scripts/spring.mjs --tokens --format reanimated`，写进 `src/theme/springs.ts` 供 `react-native-reanimated` 调用。
   ```ts
   export const springs = {
     snap: { stiffness: 503.6, damping: 39.49, mass: 1 },
     glide: { stiffness: 223.8, damping: 29.92, mass: 1 },
   };
   ```
2. **进场与离场**：用 Reanimated 的 `entering` 和 `exiting` 布局动画，进场挂弹簧参数，离场用更短的 `Easing.in`。
   ```tsx
   <Animated.View
     entering={FadeInDown.springify().stiffness(223.8).damping(29.92)}
     exiting={FadeOutUp.duration(130)}
   />
   ```
3. **共享元素/一镜到底**：同屏换位用 `Layout.springify().stiffness(503.6).damping(39.49)`；跨屏用 `sharedTransitionTag`。
   ```tsx
   <Animated.Image sharedTransitionTag={`cover-${id}`} source={uri} />
   ```
4. **减少动态效果怎么读**：用 Reanimated 的 `useReducedMotion()` 或 `ReducedMotionConfig`。
   ```tsx
   const reduced = useReducedMotion();
   ```

## SwiftUI

1. **手感变量放哪里**：跑 `node scripts/spring.mjs --tokens --format swiftui`，写进 `Theme/Springs.swift` 的 `extension Animation`。
   ```swift
   extension Animation {
     static let springSnap = Animation.spring(duration: 0.28, bounce: 0.12)
     static let springGlide = Animation.spring(duration: 0.42, bounce: 0)
   }
   ```
2. **进场与离场**：用 `.transition(.asymmetric(insertion:removal:))`，进场配 `.springGlide`，离场配 `.easeIn(duration: 0.13)`。
   ```swift
   if isOpen {
     PanelView()
       .transition(.asymmetric(
         insertion: .opacity.combined(with: .scale(scale: 0.96, anchor: .top)),
         removal: .opacity
       ))
   }
   ```
3. **共享元素/一镜到底**：用 `@Namespace` 配 `.matchedGeometryEffect(id:in:)`，在 `withAnimation(.springFlow)` 里切换状态。
   ```swift
   RoundedRectangle(cornerRadius: 8)
     .matchedGeometryEffect(id: "tab", in: ns)
   ```
4. **减少动态效果怎么读**：读 `@Environment(\.accessibilityReduceMotion) private var reduceMotion`，开启时只留 `.opacity` 或传 `nil`。
   ```swift
   withAnimation(reduceMotion ? .linear(duration: 0.12) : .springSnap) { isSelected.toggle() }
   ```

## UIKit

1. **手感变量放哪里**：跑 `node scripts/spring.mjs --tokens --format uikit`，写进 `Theme/Springs.swift` 的 `enum Springs` 工厂方法。
   ```swift
   let animator = UIViewPropertyAnimator(
     duration: 0.28,
     timingParameters: UISpringTimingParameters(dampingRatio: 0.88, initialVelocity: .zero)
   )
   ```
2. **进场与离场**：进场先把 `alpha = 0`、`transform = CGAffineTransform(scaleX: 0.96, y: 0.96)`，再用 `Springs.glide()` 推回 `.identity`；离场用 `0.13s` 的 `.curveEaseIn`。
   ```swift
   let anim = Springs.glide()
   anim.addAnimations { panel.alpha = 1; panel.transform = .identity }
   anim.startAnimation()
   ```
3. **共享元素/一镜到底**：自定义 `UIViewControllerAnimatedTransitioning`，在 `transitionContext.containerView` 中把源视图 frame 用 `Springs.flow()` 插值到目标 frame（iOS 18+ 可直接用 `UIViewController.Transition.zoom`）。
   ```swift
   detailVC.preferredTransition = .zoom { _ in sourceCell }
   ```
4. **减少动态效果怎么读**：读 `UIAccessibility.isReduceMotionEnabled`，为 `true` 时不改 `transform`，只做短淡入淡出。
   ```swift
   if UIAccessibility.isReduceMotionEnabled { panel.transform = .identity }
   ```

## Jetpack Compose

1. **手感变量放哪里**：跑 `node scripts/spring.mjs --tokens --format compose`，写进 `ui/theme/Springs.kt` 的 `object Springs`。
   ```kotlin
   object Springs {
     fun <T> snap(): SpringSpec<T> = spring(dampingRatio = 0.88f, stiffness = 503.6f)
     fun <T> glide(): SpringSpec<T> = spring(dampingRatio = 1f, stiffness = 223.8f)
   }
   ```
2. **进场与离场**：用 `AnimatedVisibility`，`enter` 配 `Springs.glide()`，`exit` 配 `130ms` 的 `FastOutLinearInEasing`。
   ```kotlin
   AnimatedVisibility(
     visible = open,
     enter = fadeIn(tween(200)) + scaleIn(Springs.glide(), initialScale = 0.96f),
     exit = fadeOut(tween(130, easing = FastOutLinearInEasing)) + scaleOut(tween(130), targetScale = 0.96f)
   ) { Panel() }
   ```
3. **共享元素/一镜到底**：外层包 `SharedTransitionLayout`，配对组件加上 `Modifier.sharedElement(rememberSharedContentState(key), animatedVisibilityScope, boundsTransform = { _, _ -> Springs.flow() })`。
   ```kotlin
   Modifier.sharedBounds(rememberSharedContentState("card-$id"), animatedVisibilityScope)
   ```
4. **减少动态效果怎么读**：读取系统 `Settings.Global.ANIMATOR_DURATION_SCALE`（或 `LocalContext` 的动画缩放系数），为 `0f` 时只切状态不播位移。
   ```kotlin
   val scale = Settings.Global.getFloat(context.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f)
   ```

## Flutter

1. **手感变量放哪里**：跑 `node scripts/spring.mjs --tokens --format flutter`，写进 `lib/theme/springs.dart` 的 `class Springs`。
   ```dart
   class Springs {
     static const snap = SpringDescription(mass: 1, stiffness: 503.6, damping: 39.49);
     static const glide = SpringDescription(mass: 1, stiffness: 223.8, damping: 29.92);
   }
   ```
2. **进场与离场**：用 `AnimatedSwitcher`（设置 `switchInCurve: Curves.easeOutCubic`、`switchOutCurve: Curves.easeInCubic`、`reverseDuration: Duration(milliseconds: 130)`），或 `AnimationController.animateWith(SpringSimulation(Springs.glide, 0, 1, 0))`。
   ```dart
   AnimatedSwitcher(
     duration: const Duration(milliseconds: 220),
     reverseDuration: const Duration(milliseconds: 130),
     transitionBuilder: (child, anim) => FadeTransition(opacity: anim, child: ScaleTransition(scale: Tween(begin: 0.96, end: 1.0).animate(anim), child: child)),
     child: isOpen ? const Panel(key: ValueKey('open')) : const SizedBox.shrink(),
   )
   ```
3. **共享元素/一镜到底**：跨路由用 `Hero(tag: 'item-$id', child: ...)`；同页滑块换位用 `AnimatedAlign` 或 `SpringSimulation` 驱动位移。
   ```dart
   Hero(tag: 'card-${item.id}', child: CardThumb(item: item))
   ```
4. **减少动态效果怎么读**：读 `MediaQuery.disableAnimationsOf(context)`，为 `true` 时直接跳到终点值。
   ```dart
   final reduced = MediaQuery.disableAnimationsOf(context);
   ```

## 触觉与声音

触觉与声音是视觉动效的物理延伸，必须和画面变化在同一帧（如开关越过阈值、长按满圈、打卡落定那一刻）触发，绝不滞后。

### 触觉（Haptics）

| 平台 | API 与档位 | 兼容与降级 |
| --- | --- | --- |
| Web | `navigator.vibrate?.(10)`（轻触 `8–12ms`；错误双击 `[12, 40, 18]`） | 多数 iOS Safari 与 WebView 不支持 `navigator.vibrate`，调用前必须用 `typeof navigator.vibrate === "function"` 或可选链静默降级，不得报错或阻塞视觉反馈 |
| iOS（SwiftUI） | `.sensoryFeedback(.impact(weight: .light), trigger: isOn)`、`.sensoryFeedback(.success, trigger: isDone)` | iOS 17+ 原生修饰符；旧系统降级到 UIKit 发生器 |
| iOS（UIKit） | `UIImpactFeedbackGenerator(style: .light)`、`UISelectionFeedbackGenerator`、`UINotificationFeedbackGenerator` | 手势开始时先调 `.prepare()` 唤醒线性马达，越过阈值瞬间调 `.impactOccurred()` |
| Android | `view.performHapticFeedback(HapticFeedbackConstants.CLOCK_TICK)`（或 `CONFIRM` / `REJECT`）；Compose 用 `LocalHapticFeedback.current.performHapticFeedback(HapticFeedbackType.TextHandleMove)` | 遵守系统触感总开关，不要申请 `VIBRATE` 权限用长震动马达代替精细触觉常数 |
| Flutter | `HapticFeedback.lightImpact()`、`HapticFeedback.selectionClick()`、`HapticFeedback.mediumImpact()` | 跨 iOS 与 Android 自动映射到系统级线性马达反馈 |

```js
// Web 安全触发触觉：iOS 不支持时静默跳过
export function haptic(pattern = 10) {
  if (typeof navigator !== "undefined" && typeof navigator.vibrate === "function") {
    try { navigator.vibrate(pattern); } catch {}
  }
}
```

### 声音（Sound）

1. **默认关闭**：网页与效率工具默认静音，只在用户显式开启音效开关（或游戏化/乐器/打卡等明确需要声音的场景）时启用，并提供随时可关的入口。
2. **只在用户主动操作后播放**：必须在 `click`、`pointerdown`、`keydown` 等用户手势回调中触发；首屏加载、滚动进入视口、后台轮询更新绝不自动发声。
3. **音量克制、短促干净**：界面反馈音时长控制在 `20–80ms`，增益（Gain）不超过 `0.12–0.15`，像是木质卡扣或纸页轻碰，不用刺耳的高频电子蜂鸣；系统开启「减少动态效果」或处于静音模式时一并静默。
