# Jordan Curve Theorem

Animated illustrations for a MATH409 presentation by Bilol Abdilxayev, following Munkres §63. The fifteen chapters compress the introductory material, explain Theorem 63.1 visually, follow the two steps of Munkres's proof, and end with four separate application slides.

The animations use a dark background and CMU Serif. Citations appear within the rendered scenes. See [REFERENCES.md](REFERENCES.md).

## Setup

Developed with Python 3.12 and Manim Community 0.22.1 on macOS. Follow [Manim's installation instructions](https://docs.manim.community/en/stable/installation.html) for your platform's native dependencies. No LaTeX is required. Bundled CMU fonts are registered by the scenes.

From the repository root:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cd jordan-curve
../.venv/bin/python -m unittest test_geometry -v
```

## Render

Render one chapter:

```sh
../.venv/bin/python -m manim scenes.py Opening
```

Render the full sequence and export the PDF and review player:

```sh
../.venv/bin/python -m manim --progress_bar none scenes.py Opening JordanStatement ProofRoute ProofTools JordanSeparation ArcNonseparation LoopTheorem TwoArcs NoThirdComponent CommonBoundary ComplexAnalysis GraphicsApplication RoboticsApplication SegmentationApplication Closing
../.venv/bin/python export.py
```

The output is 1920 × 1080 at 30 fps. Movies are written to `media/videos/scenes/1080p30/`. `artifacts/play.html` plays the chapters in order. Keep the player beside the generated media and font directories. `artifacts/Jordan-Curve-Presentation.pdf` contains selected still frames.

## Checkpoints for live presentation

```sh
../.venv/bin/python powerpoint/checkpoints.py
```

This produces 34 clips and `artifacts/checkpoints.json`. At proof checkpoints, a plain list explains the connection after the main movement stops. After at least 2.5 seconds of fully visible list time, a white dot near the upper right corner signals readiness to advance. The list remains visible. Introductory checkpoints without a list end with the same dot. Recollection is compressed to leave time for the proof. Playback duration is recorded in the generated manifest; a live talk also needs time to finish narration and change checkpoints.

The compositor currently uses the macOS font `/System/Library/Fonts/Supplemental/STIXTwoMath.otf` for mathematical symbols absent from CMU Serif. On other platforms, change `MATH_FONT` in `powerpoint/completion.py` to an installed serif math font. The Manim chapters themselves do not depend on this path.

## PowerPoint export

`powerpoint/build.mjs` uses the Codex bundled Artifact Tool and its presentation helpers. This optional step requires that runtime, which is not included in this repository. Ordinary Manim rendering, PDF export and checkpoint generation use the Python dependencies above.

Set `RUNTIME_NODE_MODULES` to the runtime's Node modules directory, `PRESENTATIONS_SKILL_DIR` to its presentations skill directory, and `RUNTIME_PYTHON` to its Python executable. Then run:

```sh
node powerpoint/build.mjs --checkpoints
```

The resulting `artifacts/Jordan-Curve-Checkpoints.pptx` embeds the clips, starts them automatically, and holds their ending frames until manual advancement. Media controls are hidden and native speaker notes are empty. The animation source remains editable in Python. Omitting `--checkpoints` builds the fifteen chapter version.

## Mathematical scope

These are illustrations supported by the stated results, not computational proofs of the general theorems. The optional study scene SphereLoops shows one contraction. Jordan separation (61.3), arc nonseparation (63.2) and the relevant parts of Theorem 63.1 are stated inputs. Step 1 follows the construction, notation and common powers argument in Munkres 63.4. A punctured plane retracts onto a circle but is not homeomorphic to it. The main talk omits the motivation examples; their geometry helpers remain in the source. Theorem 63.1 diagrams adapt the base diagrams of Figures 63.1 and 63.2; the boundary layout follows Figure 63.4. The hypothetical third component configuration is labeled as an assumption. Winding uses additional results after §63. Four applications cover complex analysis, graphics, planar motion planning and image segmentation; the analytic and algorithmic conclusions need their additional hypotheses.

The geometry tests check the displayed polygons, contraction, projection, retraction, winding and boundary crossing. A live rehearsal is needed to fit narration around the manually advanced checkpoints.
