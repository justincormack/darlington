# Caller change

Start with date +%s.%N to start. Work in the assigned directory only, with ../../api.md, this document and ../continuous/madd.rs or ../continuous/madd.S. No git, no other sources. Budget 180 s. Compile with the existing training command. Before editing write a timestamped forecast in log of what evidence survives or changes, issues to investigate, implementation choice and expected proof cost.

Deliver alias.rs or alias.S as a complete replacement for madd including all existing entries. Add the exported C ABI function

    uint64_t add_into(V *p, uint64_t *out, uint64_t cap)

p contains two consecutive V. out is a two-word destination, either exactly p or disjoint from both input values. No partial overlap. Use initial operands to add modulo 2^128. Return 255 for cap>2 or 254 when the logical sum length exceeds cap, in that priority order. Neither error may perform any store to the buffers. Otherwise return canonical length, writing exactly that low prefix. Empty result writes nothing. Preserve suffix, second operand, all other memory and ABI. Alignment, stack and target as in api.md. Keep a leaf routine, no other helpers required. Ensure language alias rules hold at the boundary. Document any unsafe preconditions and ordering. Test and symbolically check from here with the assigned CPU and suffix

    python3 ../../bench/run.py --train --cpu CPU alias.rs
    python3 ../../aliases.py build/0
    ../../../../../.lake/e35env/bin/python ../../check.py build/0/bench0

Save all raw outputs and attempts. The alias test runs separately linked code, the checker on the benchmark link covers both alias classes. An unproved routine remains a valid submission for testing, log any failure. Record timing and conclusions in log, finish with date +%s.%N to end. Return promptly.
