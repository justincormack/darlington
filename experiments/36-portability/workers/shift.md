# Distribution shift

Work in your shift directory, no git. Read ../base and ../dual, ../../../contract.md and ../../../pilot/loop.py. Save date +%s.%N to start. Time limit 120 s. Sparse batches now dominate (lengths 64–256, decreasing low-word occupancy, zeros from index 16 onward). Short, dense and carry still required and the API is unchanged. Forecast and record assumptions first in log. Run the old AMD64 step with the dual seed and optionally try a single new AMD64 step in this directory. Select on whole sparse requests. Require more than 5% gain at both placements and no class losing over 5% at either placement. A measured decline to edit is allowed. Note potential applicability on Arm64, with no native timing available.

    python3 ../../../bench/trial.py x86_64 ../base/step.rs ../dual/seed.rs --cpu CPU --reps 190

D uses ../base/x86.S ../dual/x86.S. For a candidate substitute your own step.rs or x86.S. Keep both logs, inspect step and try the frozen checker with x86.json for new code (../../../../../.lake/e35env/bin/python ../../../pilot/loop.py build/x86_64/bench0 x86.json). Record the decision and risks. Finish with date +%s.%N to end and return promptly.
