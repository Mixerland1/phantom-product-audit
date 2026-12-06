# Support hero motion – candidate, 06.12.2026

Scope: only support.html first screen, page-owned script and support test. Base c9ce0b4f39cf1d22751bc76c86ce2696500e1605. Existing approved home and news are the design references; no shared CSS/JS, text, navigation, assets, registry statuses or production modifications. The legal consent document is not a motion target.

## Design
- Distinct network of eight geometric routed traces and 22 node positions, with three translucent geometric plates, behind the existing search and documentation panel. Pale steel blue, sparse muted red. Separate light and dark palettes. Left-side mask protects copy; no new raster or external resource.
- Pulse uses the exact same SVG path as each static track, pathLength=100, dash 2.5/97.5 (red accent 1.8/98.2), 14–23 s linear period. Paths begin/end outside the source viewport; the dash pattern wraps with the same period and remains on its own track. No pixel tracing or random off-track particles.
- Plates translate only 16 px horizontally and 12 px vertically over 22–28 s alternate cycles; mobile/tablet disables plate motion and reduces scene opacity. Soft halo 24 s alternate. Content and decorative elements use separate stacking layers; pointer events disabled for scene.
- Static scene if JS unavailable or reduced motion selected. Pause toggle keyboard accessible; pauses when out of viewport, hidden tab, or explicitly paused. The explicit choice is stored in sessionStorage for later support pages.
- Browser checks: 375/768/1024/1440 × 2 themes, separate real-motion and reduced-motion cases; verify matching paths, real phase progression, fixed layout, no horizontal overflow, keyboard pause/resume, off-screen stop and runtime reduced-motion switch. Capture viewport images. No synthetic mail or external traffic.
- Visual approval: candidate only; review live preview in both themes and desktop/mobile. A passing automated run is not visual acceptance. No measured Lighthouse/CLS or full-cycle visual observation at authoring time. Subsequent backgrounds require explicit approval of the support hub design first.
