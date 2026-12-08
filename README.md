<div align="center">

# EYE YO4RU

**A procedural ASCII eye renderer.**

[![YO4RU](https://img.shields.io/badge/YO4RU-B5121B?style=flat-square&logoColor=white)](https://github.com/YO4RU)
[![Python](https://img.shields.io/badge/Python-000000?style=flat-square&logo=python&logoColor=B5121B)](https://www.python.org/)
[![NumPy](https://img.shields.io/badge/NumPy-242424?style=flat-square&logo=numpy&logoColor=F0F0F0)](https://numpy.org/)
[![Pygame](https://img.shields.io/badge/Pygame-404040?style=flat-square&logo=pygame&logoColor=F0F0F0)](https://www.pygame.org/)

`B5121B` · `000000` · `GRAPHITE` · `OFF-WHITE`

</div>

---

A real-time procedural eye renderer built with Python, NumPy and Pygame.

The eye is drawn using colored ASCII characters and mathematical rendering techniques. It tracks the mouse with smooth movement, changes pupil size based on cursor proximity, blinks automatically and reacts to interaction with glitch effects.

## FEATURES

- Procedurally rendered crimson iris
- Spherical projection and dynamic eye movement
- Real-time mouse tracking
- Smooth spring-damper motion
- Dynamic pupil scaling
- Automatic and manual blinking
- Procedural eyelids, shadows, lashes and eye details
- Colored ASCII character rendering
- Interactive scanline and row-shift glitch effects
- Cached glyph rendering for improved performance

## REQUIREMENTS

- Python 3.10+
- NumPy
- Pygame

## INSTALLATION

```bash
pip install numpy pygame
```

## USAGE

Save the source code as `main.py`, then run:

```bash
python main.py
```

## CONTROLS

| Input | Action |
|:--|:--|
| Mouse movement | Move the eye's gaze |
| Left click | Blink and trigger interaction effects |
| `SPACE` | Trigger a manual blink |
| `G` | Trigger a glitch effect |
| `ESC` | Exit the renderer |

## CONFIGURATION

Adjust the ASCII output resolution in the source:

```python
COLS = 168
ROWS = 74
```

Higher values produce a denser character grid and may require more processing power.

## ENGINE

`CrimsonEyeEngine` handles the eye's procedural state, movement physics, texture calculations and frame generation.

The rendering pipeline combines spherical projection, iris and pupil masks, procedural shading, eyelid geometry, lighting, noise and character-based color mapping.

## DEVELOPER

<div align="center">

**YO4RU**

[![GitHub](https://img.shields.io/badge/GitHub-YO4RU-B5121B?style=flat-square&logo=github&logoColor=F0F0F0)](https://github.com/YO4RU)

`xMaSrY` — Built with Python.

</div>
