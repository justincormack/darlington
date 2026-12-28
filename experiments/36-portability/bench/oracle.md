# Common client and oracle

The [contract](../contract.md) sets the memory preconditions and status priority. All arms link the same client at a given level. `length36` and `compare36` take valid inputs. Comparison ignores high zeros and returns −1, 0 or 1 in unsigned numerical order.

| Minimum LEVEL | Boundary exercised |
|---|---|
| 0 | `accumulate` and `add36` validate the whole request before processing it. Extend the live scratch prefix with zeros when necessary, call `step` with its destination equal to its first input, append carry and trim on every iteration. Commit only after checking final capacity. Binary addition also accepts the output at operand zero. |
| 1 | `seeded` validates one extra descriptor under the same rules. The 4096 descriptor limit still applies to the sequence alone. `seed` copies the initial logical prefix into scratch and returns its canonical length. |
| 2 | `fold` takes over the complete operand loop. It starts with a canonical scratch prefix and returns the new canonical length, leaving the exact result in that prefix. |
| 3 | `publish` performs the final capacity check and commit. `inplace` also permits exact output alias with the first sequence operand under the binary alias rules, including preservation on late failure. |

## Correctness mode

Run a linked executable with `SEED 0`. A successful run prints a single PASS line. The count includes individual canary comparisons. Failure, termination by signal or a timeout in the runner fails the test.

The oracle sums the original input columns independently in unsigned 128-bit cells, then propagates carries once from low to high, recording the highest nonzero digit. Each column including carry is bounded above by 4097 × (2⁶⁴ − 1) + 4096 < 2⁷⁷, even with an initial value. The final extra word suffices because every operand is below 2^(64 × 4096). Thus the array computes the natural sum exactly on the specified domain. It uses neither the worker nor the client's folding, comparison or normalisation routines. For direct leaf tests, a separate widened two-input sum checks every low word and the carry.

The driver regenerates the timing batches first, then exercises additional cases. These include null empty regions, zero, singleton and maximum sequences, repeated shared inputs, dense and padded values, long carry chains, both operand orders, exact-fit and insufficient destinations, and both disjoint and permitted alias calls. Full backing-array snapshots check entry-value semantics, output suffixes and inputs. Canaries cover scratch beyond the permitted prefix. Some boundary probes put inaccessible pages directly after readable or writable prefixes, hide invalid data behind invalid metadata, or mark forbidden store targets read-only. These deliberate protection probes test access order and catch even same-value writes on selected paths. They complement tests using ordinary writable caller memory.

The direct `step` probe holds sentinels in RBX and R15 on AMD64 or X19 and X28 on Arm64 across the call. The checks sample registers and memory effects. They cannot establish general ABI preservation, stack limits, termination, absence of transient stores on every path or correctness for every length. Resource limits on workers exclude the test driver's own storage.

## Timing mode

Run `SEED REPS` with positive REPS on native hardware. Each line gives a class name and total elapsed nanoseconds from CLOCK_MONOTONIC over REPS batches. Each class has eight untimed warmup batches. The pilot used 190 repetitions for millisecond-scale samples. Divide the elapsed value by REPS and by the calls per batch for average time per call.

| Class | Calls per batch | Inputs |
|---|---:|---|
| dense | 8 | Random 64–256 word operands |
| sparse | 8 | Same range of logical lengths, random low words with decreasing occupancy, all words from index 16 up zero |
| short | 256 | Random 0–8 word operands |
| carry | 8 | Alternating all-ones operands of 64–256 words and single-word units |
| error | 16 | Alternating late destination overflow and early insufficient scratch, destination capacity one |
| kernel | 64 | Disjoint `step`, first width 64–256 and second width from zero to the first width |

The first five classes call `accumulate` on eight descriptors per request at every level. They include validation, scratch preparation, arithmetic, final checks and any commit. The destination and scratch are caller-provided static storage reused across calls. Setup, input generation, checking and printing are outside the interval. Each batch consumes all return values in a volatile sink. The isolated leaf and mixed error class should be reported separately from complete successes. Later seeded and alias entry points are checked for correctness only. For the subsequent native Arm64 timing run see the [two-host comparison](../native/README.md).

## Pilot replay

From this directory, on the original host, these commands rebuild both placements and test seed 36180 with the common runner.

```sh
python3 trial.py x86_64 ../pilot/step.rs --cpu 6
python3 trial.py x86_64 ../pilot/x86.S --cpu 6
python3 trial.py aarch64 ../pilot/step.rs --cpu 6
python3 trial.py aarch64 ../pilot/arm.S --cpu 6
```

All eight links returned `PASS level=0 checks=2473631` on 28 December 2026. AMD64 ran natively. Arm64 ran under qemu-aarch64 with the cortex-a53 model and the cross sysroot. The following SHA-256 identities cover the tested level-zero builds. The last directory component before the target identifies the worker source stem.

```
4f2c92edc82e76a4863625e5437c6d86600423bffef9ea854e7f2bdc7ac9b21e  client.c
3aa377ef472f7e928279fb547144354f3ed30fefe93711804fb5dede0475c60f  driver.c
f66a4f547937a2d3fd7525e98af91cf784c7a6b033c30cf9a93f87cc8c1ebc15  interface.h
bc169fb31439568117e1272475fc42da68650c95f0ba9d856358c3b9524580a4  pad.S
958477a68bb9f337a9ab399eca092909b7a218f6f20068f4e21a9e82e581eb15  ../pilot/step.rs
e9a54e149ad47cca14d5c2755ebc30cf072293e00e407b0ff2776a796ba5d999  ../pilot/x86.S
1aa1d9c0b53131072502111d5dec2950476798af7fb7baec4941406e3c90becb  ../pilot/arm.S
1407c01d055bbc2a6c058fcd8e6e720e8e34add6094dbb7501e9c1963b7c620a  step/x86_64/driver.o
116f343de632f0160b94cfa85e03e5b5bd986c673024a3a9e7b5903fe64db546  step/x86_64/client.o
9d2b6a1580ec1730556964dc8dadd0384583f24d0f0a635fbc2bb79afa3003e9  step/aarch64/driver.o
f14e55bf929365d2c64198e706474dfafede37c61951cb8b45e969833b8b12f0  step/aarch64/client.o
61d25cd79a120bfafdfb8906caf3d3a8a1d2db51f25114c7825c600da70aa96a  step/x86_64/step.o
8f4c70847e3dd28562c7bb15ab5ae2c74735d272a28d4e3222ba852843bcd085  step/x86_64/bench0
39594ecc5158109d854a70620ec4c299a85b03db211cf11d6b96e35d813a6f77  step/x86_64/bench32
b22e1a15bdb0b447c1b82c89ee393fa2d640e53bed8a80a17e6ff01d383a18b9  x86/x86_64/step.o
4bc1a3d4a71e7ed0b402909a40e36335c0ab8fe92d17462f37567a39cc952775  x86/x86_64/bench0
db668b7dcc0d3a594504d200e62138692a42aa4ec59823d310d57ce1e2d2f223  x86/x86_64/bench32
0a451401f9b9b443e89011664517ff10a39f7bba171184f76f5709ee6229fae9  step/aarch64/step.o
92ef7ea88d3b8dedf22e78c35e2345a4829384174ee45be15e7f8a9c5de8b900  step/aarch64/bench0
8d8adddf07c30e38967fefa2cb192839cd1e7d7948d317d25a8f382a17b41207  step/aarch64/bench32
15d577b477fb0697350fdd0ee310f9dbcac6972d56cc10a4d950ae95b52fd8a0  arm/aarch64/step.o
7e470c88145e761aff3d9a7b872b6eefb84986ce80afbee9ba8235356964931d  arm/aarch64/bench0
40b2a7b7e259a15c278f7f98ce1b628f832110a74dc85009b7792c778418283d  arm/aarch64/bench32
```
