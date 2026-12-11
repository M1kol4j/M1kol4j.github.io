# Run log: example.run

<!-- An example log. With RUNLOG set (see the Makefile), make runlog adds new events in time order;
     nothing already here is changed. Edit or delete any line; add your own as list items
     starting with **t = <time>**. -->

- **t = 0** · 2026-12-01 · started from the relaxed `example.base` snapshot 40 on `develop` @ `c95c7b3340`: uniform 48 km grid, MPI 8 × 8 × 1 = 64 ranks
- **t = 12** · 2026-12-03 · snapshot 52 → 53 · the 24 km band switched on for −1 ≤ z ≤ 4 Mm
- **t = 15** · 2026-12-04 · restart after a node failure; nothing changed
- **t = 18** · 2026-12-06 · verdict: the band resolves the shocks; the next run keeps it
