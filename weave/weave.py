"""weave.py: three cloths on one loom, differing only in where the twill turns round.

A loom with S shafts. The warp ends are threaded onto the shafts one after another, climbing
(shaft 1, 2, 3, ...) until the draft says "turn", then descending, and so on: a point twill.
The cloth is woven "as drawn in": the treadles are pressed in the same order the shafts were
threaded. The tie-up is a balanced twill. So the whole cloth is decided by ONE sequence of
letters, a = go on, b = turn round:

  periodic    a a a a a a a b, repeated          the weaver's ordinary diamond twill
  fibonacci   the Fibonacci word a b a a b a b a ...   never repeats, never random
  random      turns thrown at the same rate as the Fibonacci word's, by a seeded die

    python weave.py            writes cloth_periodic.png, cloth_fibonacci.png,
                               cloth_random.png and triptych.png beside this file
    python weave.py --control  proves the float counter can see (plain weave = 1,
                               a straight 2/2 twill = 2, a planted long float found)

It also prints what a weaver would ask before warping: the longest FLOAT (how many threads
a yarn passes over before it is bound down again; a long float snags, and a cloth with
floats past five or six is not sound), and whether the draft repeats within the cloth.
"""
import os
import random
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
S = 8                      # shafts, and treadles
UP = (0, 1, 2, 5)          # the tie-up: shaft s rises on treadle t when (s - t) mod S is here
N = 233                    # warp ends and weft picks (a Fibonacci number, for the look of it)
CELL = 5                   # pixels a thread


def fibonacci_word(n):
    a, b = 'a', 'ab'
    while len(b) < n:
        a, b = b, b + a
    return b[:n]


def periodic_word(n, every=8):
    return ''.join('b' if (i % every) == every - 1 else 'a' for i in range(n))


def random_word(n, rate, seed):
    rng = random.Random(seed)
    return ''.join('b' if rng.random() < rate else 'a' for _ in range(n))


def thread(word):
    """The shaft each end goes on: climb, and turn round at every b."""
    p, d, out = 0, 1, []
    for ch in word:
        out.append(p)
        if ch == 'b':
            d = -d
        p = (p + d) % S
    return out


def drawdown(shafts, treadles):
    """cloth[i][j] is True where the WARP end j lies over the weft pick i."""
    up = np.zeros((S, S), dtype=bool)
    for s in range(S):
        for t in range(S):
            up[s, t] = ((s - t) % S) in UP
    return up[np.array(shafts)[None, :], np.array(treadles)[:, None]]


def longest_run(rows, value):
    best = 0
    for row in rows:
        run = 0
        for v in row:
            run = run + 1 if v == value else 0
            if run > best:
                best = run
    return best


def floats(cloth):
    """(longest weft float, longest warp float): a weft floats along a row where the warp is
    down; a warp floats down a column where it is up."""
    return longest_run(cloth, False), longest_run(cloth.T, True)


def smallest_period(word):
    n = len(word)
    for p in range(1, n // 2 + 1):
        if all(word[i] == word[i + p] for i in range(n - p)):
            return p
    return 0


def render(cloth, warp=(34, 52, 104), weft=(232, 222, 196)):
    """Each crossing is a little length of the thread that lies on top, shaded across its
    width so it reads as a round yarn: the warp runs down the page, the weft across."""
    h, w = cloth.shape
    img = np.zeros((h * CELL, w * CELL, 3), dtype=np.float64)
    prof = np.array([0.62, 0.9, 1.0, 0.9, 0.62])          # dark at the yarn's edges
    assert len(prof) == CELL
    warp_tile = np.array(warp)[None, None, :] * prof[None, :, None] * np.ones((CELL, 1, 1))
    weft_tile = np.array(weft)[None, None, :] * prof[:, None, None] * np.ones((1, CELL, 1))
    for i in range(h):
        for j in range(w):
            img[i * CELL:(i + 1) * CELL, j * CELL:(j + 1) * CELL] = warp_tile if cloth[i, j] else weft_tile
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))


def control():
    plain = drawdown_plain()
    twill = np.array([[((i - j) % 4) < 2 for j in range(40)] for i in range(40)])
    planted = twill.copy()
    planted[7, 10:21] = False                              # an eleven-thread weft float,
    planted[7, 9] = True                                   # bound down at both ends (the twill's
    planted[7, 21] = True                                  # own floats beside it would lengthen it)
    got = (floats(plain), floats(twill), floats(planted)[0])
    ok = got == ((1, 1), (2, 2), 11) and smallest_period(periodic_word(64)) == 8 and smallest_period(fibonacci_word(233)) == 0
    print('control: plain weave floats %s, straight 2/2 twill %s, planted weft float %d, '
          'period of the periodic word %d, of the Fibonacci word %d' %
          (got[0], got[1], got[2], smallest_period(periodic_word(64)), smallest_period(fibonacci_word(233))))
    if not ok:
        print('CONTROL FAILED: the counters cannot be trusted; nothing reported')
        sys.exit(3)
    print('control ok')


def drawdown_plain():
    return np.array([[(i + j) % 2 == 0 for j in range(40)] for i in range(40)])


def far(n=987):
    """The same three cloths from far off: n threads each way, a pixel a crossing, and under
    each the path the threading takes over the shafts if the shafts did not wrap round (the
    walk the letters make: up on a, turn on b). Writes far.png."""
    fib = fibonacci_word(n)
    rate = fib.count('b') / len(fib)
    words = [periodic_word(n), fib, random_word(n, rate, 1202)]
    warp, weft = np.array((34, 52, 104)), np.array((232, 222, 196))
    gap, strip = 16, 120
    sheet = Image.new('RGB', (3 * n + 4 * gap, n + strip + 3 * gap), (250, 248, 242))
    for k, word in enumerate(words):
        shafts = thread(word)
        cloth = drawdown(shafts, shafts)
        img = np.where(cloth[:, :, None], warp[None, None, :], weft[None, None, :]).astype(np.uint8)
        x0 = gap + k * (n + gap)
        sheet.paste(Image.fromarray(img), (x0, gap))
        # the unwrapped walk
        p, d, walk = 0, 1, []
        for ch in word:
            walk.append(p)
            if ch == 'b':
                d = -d
            p += d
        lo, hi = min(walk), max(walk)
        plot = np.full((strip, n, 3), 250, dtype=np.uint8)
        for j, v in enumerate(walk):
            y = int(round((strip - 1) * (1 - (v - lo) / max(1, hi - lo))))
            plot[max(0, y - 1):y + 1, j] = warp
        sheet.paste(Image.fromarray(plot), (x0, n + 2 * gap))
        print('far: %-9s the threading wanders over %d shafts unwrapped (from %d to %d)' %
              (['periodic', 'fibonacci', 'random'][k], hi - lo + 1, lo, hi))
    sheet.save(os.path.join(HERE, 'far.png'))
    print('wrote far.png')


def main():
    if '--control' in sys.argv:
        control()
        return
    control()
    if '--far' in sys.argv:
        far()
        return
    fib = fibonacci_word(N)
    rate = fib.count('b') / len(fib)
    words = [('periodic', periodic_word(N)), ('fibonacci', fib), ('random', random_word(N, rate, 1202))]
    panels = []
    for name, word in words:
        shafts = thread(word)
        cloth = drawdown(shafts, shafts)                    # as drawn in
        wf, pf = floats(cloth)
        per = smallest_period(word)
        print('%-9s turns %3d of %d (%.3f)   longest float: weft %2d, warp %2d   the draft %s' %
              (name, word.count('b'), N, word.count('b') / N, wf, pf,
               'repeats every %d ends' % per if per else 'does not repeat within the cloth'))
        img = render(cloth)
        img.save(os.path.join(HERE, 'cloth_%s.png' % name))
        panels.append(img)
    gap = 24
    w = sum(p.width for p in panels) + gap * (len(panels) + 1)
    h = panels[0].height + 2 * gap
    sheet = Image.new('RGB', (w, h), (250, 248, 242))
    x = gap
    for p in panels:
        sheet.paste(p, (x, gap))
        x += p.width + gap
    sheet.save(os.path.join(HERE, 'triptych.png'))
    print('wrote cloth_periodic.png, cloth_fibonacci.png, cloth_random.png, triptych.png in', HERE)


main()
