# README artwork

Hand-written SVG, no external fonts, no scripts, no third-party image services.

Each diagram ships a light and a dark file. GitHub READMEs pick the variant with:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/<name>-dark.svg">
  <img src="docs/assets/<name>-light.svg" alt="...">
</picture>
```

| File prefix | What it shows |
|---|---|
| `banner-en` / `banner-zh` | Wordmark, tagline, and a four-step mini map |
| `term-awakening-en` / `term-awakening-zh` | Term admission and the frozen-row lifecycle |
| `pipeline-en` / `pipeline-zh` | Spec → test → implement → review → commit → distill |
| `skill-family-en` / `skill-family-zh` | The twelve generic skills and generated instances |

Font stack: `-apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", "Noto Sans CJK SC", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", Helvetica, Arial, sans-serif`.

Edit the SVG and re-check with `xmllint --noout`. The Remotion frames in `docs/looper-flow-A.png` and `docs/looper-flow-B.png` are a more detailed companion; their source is `docs/diagrams/`.
