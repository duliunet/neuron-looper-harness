# 家族关系图（Remotion 源）

两张图由 `src/LooperFlow.tsx` 里的两个 composition 渲染：

- `LooperFlowA` → `docs/looper-flow-A.png`（谁调用谁）
- `LooperFlowB` → `docs/looper-flow-B.png`（一轮生命周期）

重新渲染：把 `src/LooperFlow.tsx` 放进任意装有 Remotion 4 的项目（本项目维护者本机放在工作区的
`remotion-video` 仓），在 `Root.tsx` 注册同 id / 1600×1000 的 Composition，然后

```bash
npx remotion still src/index.ts LooperFlowA out/looper-flow-A.png --frame=0 --scale=2
npx remotion still src/index.ts LooperFlowB out/looper-flow-B.png --frame=0 --scale=2
```

图是静态帧（`durationInFrames` 仅需 ≥1），改图只改这个文件，勿手改 PNG。
