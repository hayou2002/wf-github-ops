# README hero：方向、圆角与验收

只在仓库要见人、或用户明确要重做门面时走。hero 不是装饰图，第一屏要能说清
「这是什么、给谁用」；生产规范按 C5–C6 执行。

## 1. 先出方向，不直接做成品

- 用 `beautify-github-readme` 的 asset-only 模式，不改 README 文字。
- 同一段文案出 3 个方向，构图、主色、主视觉要真的不同；每个方向渲染成 PNG 给用户选。
- 方向来自项目本身：真实界面、真实输出、结构示意、已有图标或配色，不套统一模板。
- 用户确认方向后，才做正式 SVG；不要在未确认前反复打磨一个方向。

## 2. 画布与圆角

- `viewBox` 用 `1200` 宽，hero 高度 `340–420`；嵌入用 `width="100%"`。
- 外层背景矩形给 `rx`（常用 `28`），不要另叠一层方形底板。
- 在 `defs` 里放同尺寸、同 `rx` 的 `clipPath`，所有可见内容都包进这个组：

```svg
<defs>
  <clipPath id="hero-clip">
    <rect width="1200" height="420" rx="28"/>
  </clipPath>
</defs>
<g clip-path="url(#hero-clip)">
  <rect width="1200" height="420" fill="#f5eee2"/>
  <!-- 装饰圆、光晕、网格、正文都在这里 -->
</g>
```

- 圆角外不允许有任何绘制。装饰圆和光晕最容易画出去，必须一起裁。
- 四角 alpha 必须为 `0`；只有圆角边缘 1px 抗锯齿可以带部分 alpha。

## 3. 验收

1. 结构检查：`py -3 scripts/check_hero_svg.py assets/readme/hero.svg`
2. 像素检查：渲染 1200px PNG，逐角读 alpha，四角必须全 `0`。
3. 明暗预览：分别合成到 `#0d1117` 与 `#ffffff`，900px 宽各看一次。
4. 窄屏：360px 宽看标题与必要文字是否还可读；不可读就减密度或拆图。
5. 脱敏：示例里不出现真实姓名、私聊原文、本机路径或凭据。

有 sharp 时的像素检查：

```js
import sharp from "sharp";
const { data, info } = await sharp("assets/readme/hero.svg", { density: 144 })
  .resize({ width: 1200 })
  .ensureAlpha()
  .raw()
  .toBuffer({ resolveWithObject: true });
const at = (x, y) => data[(y * info.width + x) * 4 + 3];
console.log([at(0, 0), at(info.width - 1, 0), at(0, info.height - 1), at(info.width - 1, info.height - 1)]);
```

## 4. 嵌入

```html
<p align="center">
  <img src="assets/readme/hero.svg" width="100%" alt="项目名与一句话价值">
</p>
```

只提交最终 `hero.svg`；方向小样和预览图放 `_temp/`，确认后再决定是否保留。

## 常见问题

| 现象 | 原因 | 修法 |
| --- | --- | --- |
| 四角是直角 | 外层矩形没有 `rx`，或又叠了方形底板 | 给 `rx`，删掉方形底板 |
| 角上有半透明块 | 装饰圆、光晕画到了圆角外 | 全部包进 `clipPath` |
| 暗色下角发白 | 预览器把透明区合成到白底 | 看 alpha，不要只看截图 |
| 文字太小 | 按 1200 设计、按 900 渲染 | 必要文字不小于 20 SVG 单位 |
| 看着像卡片封面 | 直接拿产品卡片充当 hero | 回到方向小样，按项目重做 |
