# Proof maintenance trial

Only read your own B directory, this file and the indicated .lean input for the current round. Work in your own directory. No external tools beyond shell, local scripting and Lean. Modules Given, Base, Edit1, Edit2 have been compiled for you. Use LEAN_PATH=. lean -o File.olean File.lean. Do not alter inputs or import additional libraries. No sorry, axioms or native_decide. Use namespace Pilot. Time cap 240 seconds aggregate elapsed from start.txt for these three sequential tasks. Save each successful check timestamp (date +%s.%N) immediately to R0.time etc. Forecast likely repair and dependencies before opening each NEXT edit (log a short forecast in forecast.md after first success, append after second success). Keep all successful proofs.

1. Read Given.lean and ../Base.lean. Write R0.lean importing Base only. Prove theorem ok0 (f : Frame) (h : Admissible f) : Spec f (rawRun f)
2. Only after 1 and forecast, read ../Edit1.lean. Write R1.lean importing R0 and Edit1. Prove theorem ok1 (f : Frame) (h : Admissible f) : Spec f (step rawNorm f)
3. Only after 2 and forecast, read ../Edit2.lean. Write R2.lean importing R1 and Edit2. Prove theorem ok2 (f : Frame) (h : Admissible f) : Spec f (step width f)

The input definitions describe fixed linked arithmetic call effects. External symbolic checking of physical operations runs separately, so prove only these exact statements. After submissions, record attempts, times, failures and reuse in note.md. No commits. Stop and report once done.
