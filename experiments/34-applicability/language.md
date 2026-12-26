# Trial language

This is a bounded caller model. A module is a JSON object mapping function names to lists of statements. Each statement is a JSON array `[name, op, ...args]` defining a fresh local. Bare string operands name earlier locals. A zero-argument helper returns its last result. There is no recursion. Each application is identified by function and statement name. Helpers may compute arguments. Entry functions contain one or more independent calls whose results are observed. Use neutral names.

| op | args | meaning |
|---|---|---|
| data | profile | immutable input for this call |
| arena | words, writable | fresh disjoint output storage of that many slots with unrestricted (1) or strict (0) suffix policy |
| cut | arena, offset | advance the view by offset words |
| stride | step | distinct in-bounds indices starting at 0 in increments of positive step, ending before input length |
| span | | indices 0 through length minus one |
| repeat | | same starting index twice (0,0) |
| id | value | forward a value |
| get | function | use the helper result |
| seal | value | erase a view or schedule guarantee at this interface. Inspect producer explicitly to recover it |
| kernel | primitive | a first-class operation, one of the primitive strings below |
| call | kernel, data, argument | invoke a first-class operation |
| pack / update | data, argument | direct primitive invocation, as below |
| count / hash | data, argument | read-only observers outside optimisation scope |

The primitive pack uses four-wide ordered odd-word compaction and modular sum, masked stores and unchanged tail. The argument is an arena or view. The proposed full-width worker needs at least n writable slots from the actual start with unrestricted suffix writes. Data profile 0 has large mixed input, 1 short input, 2 large dense input. Length is 12 for profile 1 (scalar tail only) and 32768 to 32799 inclusive otherwise. Use at least 32799 words for large profiles. Vector iterations process 16 inputs. Strict permits no transient store beyond final count. In all cases the baseline must work. For ordinary profiles use strict policy as a negative, never a short buffer.

The primitive update reads the snapshot, incrementing each scheduled element with wrapping arithmetic. The argument is a schedule. The alternative reads the current value and needs distinct in-bounds indices. Data length is 32768. Profiles 0 and 1 have stride 16 with unique and retained original respectively, profile 2 uses unique dense (span or stride 1). Negative tests may use repeat. These are the only native profile/schedule combinations. The baseline and rewrite preserve the same interface.

One abstract invocation denotes the complete corresponding native call class. The representation models static caller decisions. Views and helper results are checked at compile time. Timing uses a representative disjoint, fresh allocation of the required extent for pack, without simulating extra unused capacity. No execution time is attributed to erased evidence. Negative examples are contract tests outside the timed native mix.

Model-only edges use pack profile 4 (16 odd inputs), 5 (16 even inputs), and external (a caller-supplied view with opaque suffix policy). Exclude these from native timing. Strict permission suffices if every lane commits. The narrow registered rule requires unrestricted permission even for the scalar tail.

## Closed input assumptions

Statements use well-formed acyclic references, natural capacities and offsets, and direct data literals for each invocation. The checked fragment resolves first-class operations through local identities. All arenas are disjoint from inputs. For pack the worker sees a slice of exactly n elements at the output cursor, regardless of spare capacity in the model. For sparse updates, profile 0 and profile 1 are separate complete calls even if the same input literal is referenced in multiple requests. A literal describes a fresh request of that class. Profiles specify representative distributions for timing, not a restriction to seeds from which universal safety can be inferred.
