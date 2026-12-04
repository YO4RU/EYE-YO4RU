# CRIMSON ASCII EYE

An eye made of 12,432 live ASCII symbols.
It watches your cursor. It blinks. It doesn't forget.

> Less noise. More precision.

---

## What it does

- 3D spherical gaze with spring-damped inertia and micro-saccades
- Pupil constricts as the cursor gets closer
- Anatomical eyelids, slow natural blinking
- Click and key-triggered glitch tears
- Fully procedural texture. No external images, no assets

## Run

```bash
pip install numpy pygame
python crimson_eye.py
```

Window: 1008 x 740 @ 60 FPS. Grid: 168 x 74.

## Controls

| Input | Action |
|-------|--------|
| Mouse | Look |
| Left Click | Blink + glitch pulse |
| Space | Blink |
| G | Glitch pulse |
| Esc | Quit |

## Structure

```
crimson_eye.py   engine + window, one file
README.md
```

## Notes

- Tested on desktop only. Android / Pydroid 3 is untested, pygame support there is not guaranteed.
- Font: Consolas Bold on Windows, falls back to the system match or pygame default.

## Credits

Original concept and code: [Deathmetal-1/crimson-ascii-eye](https://github.com/Deathmetal-1/crimson-ascii-eye), MIT.
This is a trimmed single-file version with the same rendering logic.
Keep the original `LICENSE` file when you publish it.

---

**xMaSrY** | Developer: [@YO4RU](https://t.me/YO4RU) | MASRY COMMUNITY | EGO TEAM
