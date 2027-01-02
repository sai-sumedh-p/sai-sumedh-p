# How the header works

This page explains the robot in the [header](../README.md), then the [portrait](#the-portrait) and the [snake robot](#the-snake-robot).

The header is one SVG file. It has no script and no pictures inside. A Python program plans what the robot does, solves its joint angles and writes them into the file as keyframes.

## From a name to joint angles

**1. Plan the pen.** Every letter has a center line, split into pen strokes. Between strokes the pen lifts and moves on a minimum-jerk profile, so it starts and stops softly.

**2. Slide the base.** The arm rides on a rail. The base follows the wrist from a set distance, smoothed in both directions so that it never lags behind.

**3. Solve the joints.** For a wrist at $`(x, y)`$ from the shoulder, with links $`L_1`$ and $`L_2`$:

```math
r^2 = x^2 + y^2 \qquad \cos\beta = \frac{L_1^2 + r^2 - L_2^2}{2 L_1 r}
```

```math
\theta_1 = \mathrm{atan2}(y, x) + \beta \qquad \theta_3 = \varphi - \theta_1 - \theta_2
```

There are two solutions, and the arm uses the one with its elbow on the right. That keeps it over the part of the name that is still to come. The elbow angle $`\theta_2`$ follows from the elbow's position, and the wrist angle $`\theta_3`$ holds the pen at a fixed angle $`\varphi`$.

**4. Keep only what matters.** The path is planned 240 times per second. Most of those samples lie on a straight line between their neighbors, so they are dropped.

**5. Check it.** Forward kinematics runs on the final keyframes and measures how far the pen is from the planned path.

| | Result |
|:--|:--|
| Samples planned | 6,476 |
| Keyframes kept, all joints together | 2,970 |
| Largest pen error | 0.57 px, in a drawing 846 px wide |
| Time to write the name | 5.4 s |

## Why the loop takes 9.3 seconds

After writing, the arm puts the pen into its stand and moves a stack of three blocks to the other pallet and back. Each pass takes 9.3 seconds. That is the palletizing cycle time I reached on a real Mitsubishi RV-8CRL robot cell, down from 11.0 seconds.

## The portrait

A photo becomes a grid of about 3,800 dots, and the size of each dot follows the brightness of the photo. On light pages the dots are the shadows. On dark pages they are the highlights, because a dark sheet turns the picture inside out.

The print head never stops. It prints the picture, goes over it four more times, clears it and starts again. Fresh ink glows and dries within two seconds. The head speeds up, cruises and slows down on a trapezoidal velocity profile, as an industrial axis does.

## The snake robot

The snake crosses my last 26 weeks on GitHub and eats every day with a contribution. Then it winds back to the start while the days grow again. The route is a closed loop, so the snake never leaves the picture. A breadth-first search finds its way from one day to the next and keeps it off its own body wherever that is possible. Every module repeats the path of the head. Engineers call this "follow the leader", and real snake robots use it to move through pipes.

A [GitHub Action](../.github/workflows/snake.yml) draws it again every day and saves it on the `output` branch.

## Details that are easy to miss

- **Light, dark and phone.** GitHub rewrites every image rule that mentions the color scheme when a visitor forces a theme. A dark phone picture would then also show on desktops. So the phone picture comes first, has no color rule, and switches its own colors.
- **Always moving.** The drawings are loops without a pause. They also run on devices that ask for less motion.
- **Letters are shapes.** An SVG shown as an image cannot load a web font, so every letter is drawn as an outline.

## Build it

```bash
pip install fonttools brotli pillow
python studio/build.py
```

All words are in [`content.py`](content.py). The program stops if a text no longer fits its card, or if the arm cannot reach a point.

| File | What it does |
|:--|:--|
| [`arm.py`](arm.py) | Path planning, inverse kinematics, keyframes and the accuracy check |
| [`header.py`](header.py) | The animated header |
| [`portrait.py`](portrait.py) | The printed portrait and the list of tools |
| [`snake.py`](snake.py) | The snake robot |
| [`cards.py`](cards.py) | Project cards and buttons |
| [`photos`](photos) | The pictures on the project cards, cropped to fit |
| [`scenes.py`](scenes.py), [`repos.py`](repos.py) | Pictures for my other repositories |
| [`lettering.py`](lettering.py) | Text to outlines, with kerning |
| [`theme.py`](theme.py) | Colors and shared shapes |

Tool icons: [Simple Icons](https://simpleicons.org) (CC0). Lettering: [Space Grotesk](https://github.com/floriankarsten/space-grotesk) by Florian Karsten, [SIL Open Font License](fonts/OFL.txt).
