# Does a supplied state mapping help?

Two fresh AMD64 sessions got the same checker and abstract equations. [Given](given/log) also got an exact cut location, register roles for i and k and default argument equations. [Plain](plain/log) had to recover them. Each then saw an edit that moved the cut by one byte and replaced R9 with R11. Their first attempts passed all four paths on both links. Independent replay after the prefix repair agrees.

| Packet | Starting check s | Repair s | Total s |
|---|---:|---:|---:|
| Plain | 11.32 | 4.96 | 16.28 |
| Given | 11.47 | 4.19 | 15.66 |

The observed difference is smaller than ordinary orchestration noise. The starting mapping was only two roles. It was produced with the pilot, with no separate development clock. Using plain recovery as the preregistered proxy would add 11.32 s to Given and erase even the nominal gain. No payback demonstrated. This is one simple renaming, with the same arithmetic invariant and no Arm64 mapping trial. Test transfer to different state before prescribing a mapping format.

From here, after the pilot builds, run the following.

```bash
bash build.sh
for arm in given plain; do
  ../../../.lake/e35env/bin/python ../pilot/loop.py base "$arm/first.json"
  ../../../.lake/e35env/bin/python ../pilot/loop.py edit "$arm/second.json"
done
```
