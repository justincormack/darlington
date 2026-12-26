# Pilot | Continue both tasks

Before scoring, tested five independent algorithm choices per task on
calibration seed 17 and repeated on 19. At O3 a seed plus its K=8, ALT=true
change exposed more than the provisional 5% margin. In the lookup hash table
the combined change included reserving the expected row count. It cut class
1 time to 38% and 34% of starting time. On aggregate class 4 the combined
change to the fused loop took 81% and 53% of starting time. The same changes
hurt other classes. Direct lookup led the four-class geometric mean on 17
(33 microseconds versus 137 for sorted search). Two histogram banks took
20 microseconds versus 55 for columns. These are pilot observations only.
Public objectives use classes 0–3. Pilot-only classes 4–5 are replaced with
unseen generator changes for shifted evaluation.

A normal candidate build including the fixed-opt driver took about 0.3–0.5 s.
Retain 5% and extend independent remeasurement across seeds. Full request
includes allocation, index creation once, ordered queries and destruction.
The billing hot path consumes caller-owned records and produces the dense
invoice totals. Both tasks are local models. No claim about an entire service.
