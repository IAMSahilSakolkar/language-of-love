The Language of Love

A 3D blooming flower crafted from 23,000 instances of "I love you" across 117 native scripts.

Overview

• Zero Solid Geometry: Every petal, sepal, leaf, stem, and center spiral is built purely from instanced 3D text quads—no underlying flower meshes exist.
• 117 Native Scripts: Renders phrases from around the world onto a high-DPI texture atlas using custom shader UV offsets.
• 30-Second Choreography: Transitions smoothly from scattered text in the dark into a closed bud, rising stem, unfolding bloom, and reflective mirror reveal before unlocking free camera orbit.
• Interactive Language Inspector: Hover over any sentence quad to view its phrase and language name in real time.

Timeline


Time	Sequence
0–5s
	Sentences gather out of the dark into a closed bud
5–10s
	Stem rises as sepals and compound leaves form
10–16s
	Outer petals unfold layer by layer
16–23s
	Inner petals bloom and the golden-angle spiral core closes in
23–27s
	Full bloom settles into a gentle sway
27–30s
	Camera pulls back to reveal the flower and its mirror reflection, then unlocks free orbit

TimelineExport to Sheets

Run Locally

1. Clone the repository:bash
git clone https://github.com/IAMSahilSakolkar/language-of-love.git
cd YOUR_REPO_NAME
Use code with caution.
2. Install dependencies and start the dev server:bash
npm install
npx vite --open
Use code with caution.

Controls

• Timeline Slider / Replay: Scrub to any second of the 30-second bloom or replay from the beginning.
• Hover: Point at any text quad to inspect its native script and language.
• Orbit / Zoom (after 30s): Left-drag to rotate, scroll to zoom, and right-drag to pan.
