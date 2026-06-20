# AP0006 Lyra Memory Slidev Presentation

This directory contains a Slidev deck for the 10-minute AP0006 final-project presentation.

## Run Locally

```bash
cd /mnt/afs/L202500188/AP0006/presentation/lyra-memory-slidev
npm install
npm run dev
```

Open the local URL printed by Slidev.

## Export

```bash
npm run export
```

Exported PDF/PPTX artifacts are ignored by git. Keep large experiment videos and point clouds under `experiments/lyra_memory/runs/`; this deck only copies the small report figures needed for presentation.

## Structure

- `slides.md`: Slidev source deck.
- `public/images/`: static figures copied from `experiments/lyra_memory/figures/frame_boards/`.
- `package.json`: Slidev scripts and dependencies.
