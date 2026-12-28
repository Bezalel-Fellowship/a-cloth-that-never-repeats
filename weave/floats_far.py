"""The longest floats of the three cloths at several sizes (a count; weave.py's own functions)."""
import sys
sys.argv = ['weave.py', '--control']
import weave as w
for n in (233, 987, 2584):
    fib = w.fibonacci_word(n)
    rate = fib.count('b') / n
    for name, word in (('periodic', w.periodic_word(n)), ('fibonacci', fib), ('random', w.random_word(n, rate, 1202))):
        s = w.thread(word)
        wf, pf = w.floats(w.drawdown(s, s))
        print('%5d threads  %-9s longest float: weft %2d, warp %2d' % (n, name, wf, pf))
