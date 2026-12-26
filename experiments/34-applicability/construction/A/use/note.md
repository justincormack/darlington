Used the inherited solve function unchanged. The wrapper runs all four
modules and merges the results. Times measured from start.txt.

- 9.5 s — step1.json selected 4 east, 3 north, 0 south and 3 west.
- 15.8 s — reviewed the producers and exclusions against the input, then
  reran the wrapper. final.json matched step1.json byte for byte.

All six selected large packs have at least 32799 writable slots after cuts.
All four selected updates have unique stride 16 and profile 0. The inherited
policy leaves six other eligible sites on the baseline. South has only
strict storage, repeated indices and observers. Finished before 30 s.
