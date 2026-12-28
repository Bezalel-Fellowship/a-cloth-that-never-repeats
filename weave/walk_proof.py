"""walk_proof.py: the band the Fibonacci threading stays in, proved and checked.

The walk: start at height 0 heading up; read the Fibonacci word; on a, step; on b, turn
round and then step. f_1 = a, f_2 = ab, f_(k+1) = f_k f_(k-1), so |f_k| = 1, 2, 3, 5, 8, ...

For a word u walked from height 0 heading up, write
    D(u)  where it ends
    s(u)  the heading it ends with: +1 when u has an even number of b's, else -1
    M(u), m(u)  the highest and lowest height it visits (start and end included)
Walking u then v:  the copy of v starts at D(u) heading s(u), so it is v's own walk shifted
by D(u) and, when s(u) = -1, MIRRORED:
    D(uv) = D(u) + s(u) D(v)            s(uv) = s(u) s(v)
    M(uv) = max(M(u), D(u) + M(v))      m(uv) = min(m(u), D(u) + m(v))      when s(u) = +1
    M(uv) = max(M(u), D(u) - m(v))      m(uv) = min(m(u), D(u) - M(v))      when s(u) = -1

Three checks, each against the walk done letter by letter:
  1. the composition rule, at every k up to K_BRUTE
  2. the closed form (CLOSED below: six rows, period 6 in k, each row climbing 2 a period)
  3. the shaft count  floor(2k / 3) + 1  for k >= 5

    python walk_proof.py            runs the checks and prints the table
    python walk_proof.py --control  the checks must FAIL on a rule with the mirror left out
"""
import sys

import numpy as np

K_BRUTE = 32          # |f_32| = 3,524,578 letters, walked one by one
K_RULE = 90           # the rule alone, far past any word that fits in memory


def brute(k_max):
    """(D, s, M, m) for f_1 .. f_k_max, by walking every letter."""
    out = {}
    prev = np.array([False])                # f_1 = a      (True marks a b)
    cur = np.array([False, True])           # f_2 = ab
    for k in range(1, k_max + 1):
        w = prev if k == 1 else cur
        heading = 1 - 2 * (np.cumsum(w) % 2)          # the heading each step is taken with
        pos = np.cumsum(heading)
        out[k] = (int(pos[-1]), int(heading[-1]), max(0, int(pos.max())), min(0, int(pos.min())))
        if k >= 2:
            prev, cur = cur, np.concatenate([cur, prev])
    return out


def by_rule(k_max, mirror=True):
    """The same four numbers from the composition rule and the two smallest words alone."""
    out = {1: (1, 1, 1, 0), 2: (0, -1, 1, 0)}
    for k in range(3, k_max + 1):
        D, s, M, m = out[k - 1]
        d, t, hi, lo = out[k - 2]
        if s == 1 or not mirror:
            out[k] = (D + s * d, s * t, max(M, D + hi), min(m, D + lo))
        else:
            out[k] = (D - d, s * t, max(M, D - lo), min(m, D - hi))
    return out


# k = 6t + r, t >= 1:  r -> (D, s, M - 2t, m + 2t)
CLOSED = {1: (1, 1, -1, -1), 2: (0, -1, 0, -1), 3: (-1, -1, 1, -1),
          4: (-1, 1, 1, -1), 5: (-2, -1, 1, -2), 6: (-1, -1, 1, -3)}


def closed(k):
    t, r = (k - 1) // 6, (k - 1) % 6 + 1
    D, s, M, m = CLOSED[r]
    return (D, s, M + 2 * t, m - 2 * t)


def checks(mirror=True):
    walked = brute(K_BRUTE)
    ruled = by_rule(K_RULE, mirror)
    bad = []
    for k in range(1, K_BRUTE + 1):
        if walked[k] != ruled[k]:
            bad.append('rule k=%d: walked %s, rule %s' % (k, walked[k], ruled[k]))
    for k in range(7, K_RULE + 1):
        if ruled[k] != closed(k):
            bad.append('closed form k=%d: rule %s, closed %s' % (k, ruled[k], closed(k)))
    for k in range(5, K_RULE + 1):
        D, s, M, m = ruled[k]
        if M - m + 1 != (2 * k) // 3 + 1:
            bad.append('shafts k=%d: %d, formula %d' % (k, M - m + 1, (2 * k) // 3 + 1))
    return walked, ruled, bad


def main():
    if '--control' in sys.argv:
        _, _, bad = checks(mirror=False)
        if not bad:
            print('CONTROL FAILED: a rule without the mirror passed every check')
            sys.exit(3)
        print('control ok: without the mirror %d checks fail, the first: %s' % (len(bad), bad[0]))
        return
    _, _, bad_ctl = checks(mirror=False)
    if not bad_ctl:
        print('CONTROL FAILED: a rule without the mirror passed every check; nothing reported')
        sys.exit(3)
    walked, ruled, bad = checks()
    if bad:
        print('FAILED, %d:' % len(bad))
        for b in bad[:10]:
            print('  ' + b)
        sys.exit(1)
    print('ok: the rule agrees with the walk letter by letter for k = 1..%d (the longest %d letters); '
          'the closed form with the rule for k = 7..%d; shafts = floor(2k/3) + 1 for k = 5..%d'
          % (K_BRUTE, len_f(K_BRUTE), K_RULE, K_RULE))
    print('(control: with the mirror left out, %d checks fail)' % len(bad_ctl))
    print('%4s %12s %4s %3s %4s %4s %7s' % ('k', 'threads', 'ends', 'hdg', 'high', 'low', 'shafts'))
    for k in list(range(1, 19)) + [32, 60, 90]:
        D, s, M, m = ruled[k]
        print('%4d %12d %4d %3s %4d %4d %7d' % (k, len_f(k), D, '+' if s == 1 else '-', M, m, M - m + 1))


def len_f(k):
    a, b = 1, 2
    for _ in range(k - 1):
        a, b = b, a + b
    return a


main()
