# Power Garden artwork

The upgraded game has no unfilled visual asset slots.

The main world is drawn procedurally in index.html: fixed mountain/forest layers
are cached on offscreen canvases; moving machinery, air, shaft pulses, greenhouse,
Pip, clouds, water, birds, rain and fireflies are drawn at a fixed 1000 × 330 pixel
resolution. Day/night/rain use separate palettes. Canvas scales with nearest-neighbor
rendering. The tutorial has its own animated 570 × 155 canvas.

All six flower SVGs are distinct, hand-built pixel shapes with a 32 × 48 viewBox:
sunflower, clover, snowdrop, daisy, poppy and iris. Keep these filenames if replacing
them. Keep their backgrounds transparent. Scene and collection placements scale
them independently; no external image service is required.

The font is the supplied VCR_OSD_MONO_1.001.ttf. Existing font files, font notices,
legacy landscape SVG, analysis scripts and results remain available. The reference
poster is not required to run the game and is not embedded or redistributed.

Sound is synthesized through Web Audio after the player enables it. There are no
missing audio files, external fonts, libraries or network requests during play.
