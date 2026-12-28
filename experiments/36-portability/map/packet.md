# Machine-state mapping task

Work only in the assigned directory. Read ../packet.md and ../../pilot/loop.py, disassemble the indicated ELF. No other files except your own and an explicitly supplied map. No git. Timestamp date +%s.%N into start before reading. Use up to 120 seconds through first submission, then await the second task. No editing executables or checker.

Establish the linked step correspondence using a minimal JSON map. Entry d,a,b,n,m (SysV or AAPCS64 registers) for destination, two inputs, width and shorter width. At a cut, i words are done, 0<=i<=n, m<=n<=4097, k=carry 0/1. The checker verifies exact sequential writes, valid reads, ADC transition and ABI. A cut map lists non-default live register equations and optional facts. Byte offsets are relative to step. Unmapped argument registers retain entry values unless set to "_". Supply no additional assumptions. Check using

    ../../../../.lake/e35env/bin/python ../../pilot/loop.py ../base first.json >first.out

Only a completed proof counts. Record failures, commands, interpretation and time in log. Write date +%s.%N to first.end immediately on success. Return promptly. Same procedure on a later edit with edit.start, ../edit, second.json, second.out, second.end. For that round reuse your own work.
