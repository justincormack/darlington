# Existing proof obligations

Run lake build Updates in proof/ to check the original model.
This models a Rust implementation, with no extraction or Rust proof.
The interval observation is the Boolean and final cells. Each sample
is evaluated relative to the start of the interval. Validation must
finish before mutation even if a later ID alone is invalid.

* Updates.lean, Interval.snapshotAt and eraseLater. Later writes at
  the same index have identical payloads, so discarding them cannot
  affect the observation. Check this premise whenever sampling changes.
* Interval.firsts, distinct, bounded and accepted. On a list with no
  duplicate indices a current read is still the starting value.
  For a general interval retaining first visits yields such a list.
* Interval.atomic and correct. The rejected path returns the input
  untouched. A successful write saturates rather than wrapping.
* The model also records a physical write trace for a stronger
  theorem. That trace is private in this component.
