::: {align="center"}
# CRIMSON EYE

**A procedural eye renderer.**

[![xMaSrY](https://img.shields.io/badge/xMaSrY-B5121B?style=flat-square&logoColor=white)](https://github.com/YO4RU)
[![Python](https://img.shields.io/badge/Python-000000?style=flat-square&logo=python&logoColor=B5121B)](https://www.python.org/)
[![NumPy](https://img.shields.io/badge/NumPy-242424?style=flat-square&logo=numpy&logoColor=F0F0F0)](https://numpy.org/)
[![Pygame](https://img.shields.io/badge/Pygame-404040?style=flat-square&logo=pygame&logoColor=F0F0F0)](https://www.pygame.org/)

`B5121B` · `000000` · `GRAPHITE` · `OFF-WHITE`
:::

------------------------------------------------------------------------

A real-time eye renderer built with Python, NumPy and Pygame.

The eye is generated procedurally using mathematical textures, spherical
projection and colored ASCII characters. It follows the mouse, reacts to
clicks, blinks automatically and responds with visual glitch effects.

## FEATURES

-   Procedural crimson iris and eye textures
-   Real-time mouse tracking
-   Smooth spring-damper movement
-   Dynamic pupil scaling
-   Automatic and manual blinking
-   Procedural sclera details, veins and highlights
-   Colored ASCII rendering
-   Interactive scanline glitch effects

## REQUIREMENTS

-   Python 3
-   NumPy
-   Pygame

## INSTALLATION

``` bash
pip install numpy pygame
```

## USAGE

Save the source file as `main.py`.

``` bash
python main.py
```

## CONTROLS

  Input            Action
  ---------------- ---------------------------------------
  Mouse movement   Eye tracking
  Left click       Blink and trigger interaction effects
  `SPACE`          Manual blink
  `G`              Trigger glitch
  `ESC`            Exit

## CONFIGURATION

``` python
COLS = 168
ROWS = 74
```

These values control the ASCII rendering grid.

## ENGINE

`CrimsonEyeEngine` manages the eye state, movement physics, texture
sampling and frame rendering.

The rendering pipeline combines procedural noise, spherical projection,
iris and pupil masks, eyelid geometry, lighting and character-based
color mapping.

## DEVELOPER

::: {align="center"}
**YO4RU**

[![GitHub](https://img.shields.io/badge/GitHub-YO4RU-B5121B?style=flat-square&logo=github&logoColor=F0F0F0)](https://github.com/YO4RU)

`xMaSrY` --- Built with Python.
:::
