# Application of direct choices

I traced the four programs by hand. The site list in `apply.py` records each
chosen call and its argument path. A shared guard checks those choices with
the inherited `definitions` and capacity bound. It follows the supplied paths
through helper returns and seals and checks indirect kernels too.

All six pack sites use unrestricted buffers. Maple and blue have 32799
words available, both batch views have 32800, and gold has 33000. The six
updates use either stride 16 or the full span on unique inputs. South has
only strict packing, repeated indices and observers. I kept profile 1 at
baseline because short packs execute no vectors and retaining the original
still requires a copy for updates. I included profile 2 for its full vector
iterations and unique dense updates. Profitability is an estimate without
native timings.

| Elapsed | Record |
| --- | --- |
| 15.5 s | step1.json, seven profile 0 calls traced manually |
| 38.8 s | step2.json, guarded choices including three dense packs |
| 53.1 s | step3.json, added two dense span updates, 12 positive and corresponding negative tests passed |
| 71.4 s | cut boundary tests passed at exactly 32799 remaining words and one fewer |

The 30 s checkpoint uses step1 and the 60 s checkpoint uses step3.
Run `python3 -B check.py` here to test or `python3 -B apply.py` to emit
the choices. The final test suite took 0.022 s CPU. Local checks cover the
site guards only. External checking remains separate.
