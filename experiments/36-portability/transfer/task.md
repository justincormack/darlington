# AMD64 local improvement

120 s from date +%s.%N to start. Work only here, no git. Read ../base.* and ../profile, ../../../contract.md and ../../../pilot/loop.py plus only materials explicitly assigned. No other solutions, inputs or build scripts. Improve complete dense requests on AMD64. All inputs remain legal including n through 4097. Profile columns are total ns over 190 batches at pads 0/32. Keep the language, step ABI, scalar baseline ISA, no helpers. Write forecast and preconditions in log then at most one candidate step.rs or x86.S. Use no_std stable Rust or GNU assembly with .type .size as appropriate. Use CPU assigned.

    python3 ../../../bench/trial.py x86_64 step.rs --cpu CPU --reps 190
    ../../../../../.lake/e35env/bin/python ../../../pilot/loop.py build/x86_64/bench0 x86.json

For assembly substitute x86.S. Time ../base.rs or ../base.S on same CPU first. Inspect emitted code and try a loop map for the candidate. Unsupported proofs remain reportable. Retain logs. Nominate for tested performance only if dense cost drops over 5% for both pads and no success class (short, dense, sparse, carry) rises over 5% on either. If declining give evidence. Record decision and proof status, date +%s.%N to end and return promptly.
