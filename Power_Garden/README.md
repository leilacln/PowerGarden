# Power Garden — Streamlit-ready edition

For hosting instructions tailored to **leilacln/PowerGarden**, read
**DEPLOY_STREAMLIT.md**. Put this folder’s contents in your repository root,
then select **app.py** as the Streamlit entrypoint.

To test the hosted version locally:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The sections below describe the original desktop launcher. Its dependency-free
startup remains available through launch.py. The cloud edition requires Streamlit.
Plotting and report dependencies are now in requirements-analysis.txt.

# Desktop Version

A pixel-art thermodynamics game for AME 310. Turn heat into net shaft work,
solve six engineering quests, and collect six different flowers in a living
mountain greenhouse. All thermodynamic results and mission checks come from Python.

## Start playing

1. Extract the entire ZIP into a regular folder first.
2. On Windows, double-click **START_WINDOWS.bat**. Python 3.10 or newer must be installed.
3. On macOS, double-click **START_MAC.command**, or open Terminal in this folder and run `python3 launch.py`.
4. On Linux, run `python3 launch.py`.
5. The launcher opens the game in your browser. Keep the terminal open while playing.

The game needs **no pip packages, npm packages, internet connection, or account**.
The `requirements.txt` packages are only for the optional investigation/report scripts.
Do not open index.html directly: the browser needs the Python server for calculations.

The default address is http://127.0.0.1:8501/. If that port is busy, the launcher
chooses another port and prints the new address. To choose one explicitly:

```
python launch.py --port 8503
```

## What's new in this edition

- A complete cobalt-and-cream desktop design using the supplied VCR font.
- A persistent 1000 × 330 pixel habitat on **every page**, with mountains,
  pine forests, a greenhouse, moving clouds, a stream, birds, fireflies and Pip.
- A four-screen skippable tutorial with custom animated illustrations.
- Cutaway compressor/heater/turbine illustrations: rotating blades, heated
  coils, moving air, shaft-work pulses, pressure gauges and an open exhaust.
- Turbine animation speed follows the model's calculated outlet air velocity;
  heater effects respond to heat input and particle speed follows mass flow.
- Click or keyboard-focus a machine to inspect its current work/heat rate.
  Small screens have a separate row of device buttons.
- Day, night and rain scenes. Weather is decorative and does not change the physics.
- Six unique pixel flowers, individual flower animations, a growing greenhouse
  collection, a herbarium, success blooms, confetti and optional synthesized sound.
- Chapter-specific scene titles, Pip's contextual advice, and clear retry feedback.
- Progress and saved comparisons persist in this browser. Export and restore a
  garden backup from the herbarium to move between devices.
- Reduced-motion support, an artwork pause button, keyboard navigation,
  focus-contained dialogs, an H shortcut for help, and Escape to close overlays.

## How to play

The game starts in **Power Garden**. Read the brief, then use the control bench
immediately below it. **Submit my design** asks Python to check the design.
Failures show the missed targets and measured values. Success grows a flower,
saves the accepted operating point, and unlocks the next mission.

The mission brief stays fixed while controls move. There are no live pass/fail
meters or automatically revealed solutions. Hints are optional.

- **Free workshop:** open the engineering bench for all nine inputs, equipment
  explanations and state properties. Save and export operating points.
- **Compare runs:** compare named designs in tables and pressure/temperature plots.
- **Parameter study:** calculate 60 independent operating points while varying one input.
- **Field notes:** read the equations, assumptions and conservation checks.

Sound starts off. **Pause art** freezes the decorative world and CSS motion;
engineering controls continue to work. Stop equipment sets actual mass flow,
heat transfer and shaft work to zero. Tables and restart temperature retain the
selected restart prediction; the game does not model a startup transient.

## Progress and backups

Use the same browser and address when returning. Browser storage belongs to an
address, including its port number. Clearing browser data also clears progress.
The stable default port makes ordinary restarts use the same save location.
If another port is needed, restore a previously exported backup there.

Herbarium → **Export garden backup** saves flowers and comparison runs as JSON.
To restore, select the backup using **Restore backup**. Python checks every
claimed flower's inputs against its mission before importing it, and recalculates
imported runs. Existing progress is retained; at most 100 runs are retained after
an import. With browser storage disabled, export a backup before leaving.

## Scientific model

This is an open, steady-flow combination of three devices: adiabatic compressor,
externally heated heat exchanger with pressure loss, and adiabatic turbine.
Calorically perfect air uses cp = 1.005 and R = 0.287 kJ/(kg K).
There is no fuel or extra mass added, no closed return path, and no transient storage.
Kinetic and potential energy changes are neglected in the energy balances.

The greenhouse is a game illustration powered by an ideal generator: its visual
brightness responds to positive net shaft output. Plant growth represents earned
missions, not biological growth over time. Shaft pulses and particles do not
represent physical travel times. Turbine motion is a readable velocity-linked
symbol, not a shaft RPM calculation. The assumed outlet flow area is 0.10 m².
Constant specific heats become less accurate at high temperature; the rig's
mission inlet-temperature limit is 1400 K.

## Source layout

- `launch.py`: local HTTP server, startup checks and asset allowlist.
- `model.py`: authoritative Python thermodynamics model.
- `missions.py`: authoritative mission requirements and measured feedback.
- `index.html`: interface, canvas artwork, tutorial, collection and sound.
- `assets/flowers/`: six distinct vector pixel specimens.
- `assets/fonts/`: bundled fonts and license information.
- `test_model.py`, `test_missions.py`, `test_server.py`: Python checks.
- `frontend_checks.cjs`, `check_frontend.py`: optional UI-logic/canvas integration checks.
- `investigate.py`, `report_data.py`, `results/`: retained analysis tools and data.

## Validation

Run the Python tests with:

```
python -m unittest discover -p "test_*.py" -v
```

Optional frontend integration checks require Node.js 18+ and the development-only
`@napi-rs/canvas` package. Install it with `npm install`, then run:

```
python check_frontend.py
```

These execute the real interface scripts in a small DOM harness, use the actual
Python HTTP solver, and render the actual canvas artwork. They cover the tutorial,
six failing starts and passing solutions, sequential locks, static briefs,
collection, persistence, artwork pause, stopped/invalid inputs, stale submission
rejection, all five tabs, parameter studies, invalid backups and verified restore.
This is a UI-logic and drawing check, not a browser layout or screen-reader audit.
The optional Playwright screenshot helper is supplied for local browser review.

## Credits

The supplied visual reference inspired the palette, pixel landscape and retro
window chrome. The game draws its own artwork; it does not embed the reference
poster or its logos. All gameplay graphics and sound ship in this folder.
