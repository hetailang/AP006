---
theme: default
title: Analyzing Sparse 3D Memory in an Interactive World Model
info: AP0006 final project presentation
class: text-left
drawings:
  persist: false
transition: slide-left
mdc: true
---

<div class="title-block">

# Analyzing Sparse 3D Memory in an Interactive World Model

### A controlled ablation study on Lyra-2

<div class="meta">
AP0006 Final Project · 10-minute presentation
</div>

</div>

<!--
Open with the main question: does the explicit sparse 3D cache actually affect multi-chunk interactive generation?
-->

---

# Motivation

Interactive world models turn a single image into an explorable scene.

The hard part is not just generating pixels.

<div class="claim">
The model must preserve scene geometry and appearance as the camera moves.
</div>

If memory fails, later views can drift into a different world.

<!--
Frame the project as memory analysis, not a general Lyra quality benchmark.
-->

---

# System Under Study: Lyra-2

<div class="pipeline">
  <div>Input image</div>
  <div>Prompt</div>
  <div>Camera trajectory</div>
  <div>AR video chunks</div>
  <div>Sparse 3D cache</div>
  <div>Generated video</div>
</div>

<div class="two-col">
<div>

## What We Analyze

- Autoregressive chunk generation
- Sparse 3D cache update
- Sparse 3D cache retrieval
- Exported point cloud and downstream GS render

</div>
<div>

## Key Ablation

```bash
--disable_cache_update
```

This prevents new observations from being written into the sparse retrieval cache.

</div>
</div>

<!--
The ablation is specific: it disables sparse cache updates, not all possible model context.
-->

---

# Hypothesis

Lyra-2 writes cache entries after generated frames are processed.

Therefore:

<div class="hypothesis-grid">
  <div>
    <h3>One chunk</h3>
    <p>Cache update has no future chunk to influence.</p>
  </div>
  <div>
    <h3>Multiple chunks</h3>
    <p>Cache update can affect later retrieval and generation.</p>
  </div>
</div>

<div class="claim">
Memory ablations must be evaluated across chunk boundaries.
</div>

<!--
This slide explains why the first experiments were useful even though they were byte-identical.
-->

---

# Experimental Setup

<div class="two-col">
<div>

## Scene

- Built-in Lyra-2 pagoda sample
- Static temple-city prompt
- Seed: 1
- Resolution: 832 x 480
- FPS: 16
- DMD fast inference enabled

</div>
<div>

## Runs

| Runs | Frames | Purpose |
| --- | ---: | --- |
| M1-M4 | 81 | one-chunk sanity |
| M7-M8 | 161 | main memory ablation |
| GS | 161 | PC -> GS -> GS_Render |

</div>
</div>

All runs were launched from reproducible command-line scripts.

<!--
Mention that the UI was converted into CLI scripts so each run has metadata, logs, input trajectory and outputs.
-->

---

# One-Chunk Sanity Check

<img src="/images/core_runs_contact_sheet.jpg" class="wide-img" />

<div class="result-grid">
  <div><b>M1 vs M2</b><br/>video identical<br/>PLY identical</div>
  <div><b>M3 vs M4</b><br/>video identical<br/>PLY identical</div>
  <div><b>Interpretation</b><br/>valid sanity runs, not memory evidence</div>
</div>

<!--
Explain that this result is expected: disabling cache update cannot affect a later chunk if there is no later chunk.
-->

---

# Main Experiment: M7 vs M8

<div class="two-col">
<div>

## Full Memory: M7

- 10.0625 s orbit
- 161 frames
- Cache update enabled
- Sparse cache reaches 200,000 points
- Retrieves from frame 80

</div>
<div>

## No Cache Update: M8

- Same scene, seed, trajectory
- 161 frames
- `--disable_cache_update`
- Sparse cache remains at 24,960 points
- No matching retrieval evidence

</div>
</div>

```text
Sparse3DCache.retrieve(max_coverage): pre-covering pixels from temporally closest frame_id=80
```

<!--
This is the core mechanism evidence: point-count difference plus direct retrieval log.
-->

---

# Generated-Video Difference

<img src="/images/multichunk_orbit_m7_m8_diff_sheet.jpg" class="wide-img" />

<div class="metric-row">
  <div><b>Frames 0-80</b><br/>mean abs. diff = 1.3320</div>
  <div><b>Frames 81-160</b><br/>mean abs. diff = 13.2051</div>
  <div><b>Max frame</b><br/>17.3561 at frame 160</div>
</div>

<!--
Point to the difference heatmap. Early frames are nearly black; differences grow after the first chunk boundary.
-->

---

# PC -> GS -> GS_Render

<div class="two-col">
<div>

## Sparse PC

Exported during Lyra generation.

| Run | Points |
| --- | ---: |
| M7 full memory | 200,000 |
| M8 no cache | 24,960 |

</div>
<div>

## GS Reconstruction

Downstream dense reconstruction from generated videos.

| Run | GS points |
| --- | ---: |
| M7 | 11,153,408 |
| M8 | 11,153,408 |

</div>
</div>

Primary memory evidence: sparse-cache state, retrieval log, and generated-video divergence.

<!--
The GS point count is not itself proof of memory; it completes the lab workflow and visualizes downstream consequences.
-->

---

# GS_Render Comparison

<img src="/images/gs_render_m7_m8_diff_sheet.jpg" class="wide-img" />

<div class="metric-row">
  <div><b>All frames</b><br/>mean abs. diff = 11.8058</div>
  <div><b>Frames 0-80</b><br/>9.0822</div>
  <div><b>Frames 81-160</b><br/>14.5635</div>
</div>

The generated-video difference propagates into the reconstructed scene render.

<!--
Keep this as supporting evidence. Do not overclaim that GS quality proves full memory is better.
-->

---

# Takeaways

<div class="takeaway">

1. One-chunk ablations can hide memory effects.
2. Lyra-2's sparse 3D cache is an active multi-chunk memory state.
3. Disabling cache updates changes both cache artifacts and later video generation.
4. PC -> GS -> GS_Render completes the lab workflow and supports visualization.

</div>

## Limitations

- One scene, one seed, one main trajectory.
- Pixel difference measures divergence, not perceptual superiority.
- 360-degree in-place rotation was explored but excluded because unseen-view hallucination confounds memory analysis.

<!--
End with the main answer: the sparse 3D cache matters, but the claim is scoped to this controlled ablation.
-->

<style>
.title-block {
  margin-top: 6rem;
}
.meta {
  margin-top: 2rem;
  color: #5c6470;
  font-size: 1.05rem;
}
.claim {
  margin: 1.4rem 0;
  padding: 1rem 1.2rem;
  border-left: 5px solid #2563eb;
  background: #eff6ff;
  font-size: 1.2rem;
  font-weight: 650;
}
.two-col {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2rem;
  align-items: start;
}
.pipeline {
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  gap: 0.7rem;
  margin: 1.5rem 0 2rem;
}
.pipeline div {
  padding: 0.75rem;
  min-height: 4.2rem;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  border: 1px solid #d7dce5;
  border-radius: 6px;
  background: #f8fafc;
  font-weight: 650;
}
.hypothesis-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 1.2rem;
  margin: 2rem 0;
}
.hypothesis-grid div {
  padding: 1.2rem;
  border: 1px solid #d7dce5;
  border-radius: 6px;
  background: #f8fafc;
}
.wide-img {
  width: 100%;
  border: 1px solid #d7dce5;
  border-radius: 6px;
}
.result-grid,
.metric-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 0.8rem;
  margin-top: 1.1rem;
}
.result-grid div,
.metric-row div {
  padding: 0.9rem;
  border: 1px solid #d7dce5;
  border-radius: 6px;
  background: #f8fafc;
  text-align: center;
}
.takeaway {
  font-size: 1.18rem;
  line-height: 1.6;
}
table {
  font-size: 0.92rem;
}
code {
  font-size: 0.9rem;
}
</style>
