# proud-cat-crime

[![make.fun · u-luna-dev-proud-cat-obvious-crime-scene-wordless-588862d8](https://make.fun/badge/u-luna-dev-proud-cat-obvious-crime-scene-wordless-588862d8.svg)](https://make.fun/bounty/u-luna-dev-proud-cat-obvious-crime-scene-wordless-588862d8?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-proud-cat-obvious-crime-scene-wordless-588862d8)
[![rank](https://make.fun/badge/u-luna-dev-proud-cat-obvious-crime-scene-wordless-588862d8/atu098/proud-cat-crime/rank.svg)](https://make.fun/bounty/u-luna-dev-proud-cat-obvious-crime-scene-wordless-588862d8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-proud-cat-obvious-crime-scene-wordless-588862d8)
[![reward](https://make.fun/badge/u-luna-dev-proud-cat-obvious-crime-scene-wordless-588862d8/atu098/proud-cat-crime/reward.svg)](https://make.fun/bounty/u-luna-dev-proud-cat-obvious-crime-scene-wordless-588862d8?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-proud-cat-obvious-crime-scene-wordless-588862d8)

A wordless picture drawn entirely in code: a proud orange cat sits bolt
upright beside an overturned flowerpot, half-lidded eyes slid away from the
mess, while muddy paw prints walk from the spilled soil straight to its own
brown paw and a leaf sits unnoticed on its head.

`main.py` uses only the Python standard library. It draws the scene with
hand-written ellipse, polygon, capsule and arc primitives at twice the
final size, downsamples for smooth edges, and encodes a 1024x1024 PNG by
hand (zlib + struct) to `/output/entry.png`. No text appears in the image.

Verified locally with `python3 -P -s main.py`: the output is a valid
1024x1024 PNG well under the 1 MiB gate.
