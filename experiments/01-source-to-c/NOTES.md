# Experiment 01 notebook

## Smoke test

The first list sum inferred a borrowed parameter and the harness reused a fold helper from the candidate for its input check. That couples the harness to the selected candidate. Switching to an exported entry point and a distinct XOR check gave an owning parameter in the IR, a decrement inside the kernel and a single external call between timer reads. Check each subsequent candidate against the same harness.
