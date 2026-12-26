# Eight Arms, Eight Jobs, One Steaming Pot

[![make.fun · u-bryanphan-eight-arms-one-ramen-pot-918097a0](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0.svg)](https://make.fun/bounty/u-bryanphan-eight-arms-one-ramen-pot-918097a0?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0)
[![rank](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0/moraclem/u-bryanphan-eight-arms-one-ramen-pot-918097a0/rank.svg)](https://make.fun/bounty/u-bryanphan-eight-arms-one-ramen-pot-918097a0?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0)
[![reward](https://make.fun/badge/u-bryanphan-eight-arms-one-ramen-pot-918097a0/moraclem/u-bryanphan-eight-arms-one-ramen-pot-918097a0/reward.svg)](https://make.fun/bounty/u-bryanphan-eight-arms-one-ramen-pot-918097a0?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-eight-arms-one-ramen-pot-918097a0)

A focused octopus chef in a hachimaki headband runs a whole ramen
counter single-handedly — all eight arms at work at once: hoisting
noodles from the pot, ladling broth, holding a finished bowl,
sprinkling toppings, fanning the steam, reading the next order
ticket, wiping the counter, and presenting a steaming bowl to a
customer. Lanterns glow, broth shines, and two hungry silhouettes
wait at the counter.

The picture is painted entirely by `main.py` using only the Python
standard library — a hand-rolled pixel buffer, shapes, gradients
and grain, encoded as PNG with `zlib`/`struct`. No image model, no
assets, no network; the render is deterministic.

## Run

```sh
python3 main.py
```

Writes a 1024×1024 PNG to `/output/entry.png` (falling back to
`./entry.png` when `/output` is not writable).
