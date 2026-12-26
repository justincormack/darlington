I identified each target in the four modules and used the two inherited
methods with their default profiles. step1.json was ready at 16.2 seconds.
All ten requests succeeded. East has four changes, north three, west three
and south none. The explicit list is in apply.py. Run python3 -B apply.py
from here to reproduce the mapping.

The 30-second checkpoint step2.json matches step1.json. At 42.5 seconds
python3 -B check.py passed. It checked all ten producer chains against
the expected mapping and confirmed that both default requests declined
each of the other 18 invocations, including observers. The tests are
separate from explicit site selection. No native benchmark or external
checker was available in the assigned packet.

The smallest selected pack view has 32799 words remaining. Strict
arenas and repeat schedules remain unchanged. I followed the inherited
training guidance for short pack, retained sparse and dense updates
and left them on the baseline.

step3.json at 60 seconds and the final rerun at 119.0 seconds
match step1.json byte for byte. Tool CPU use was below one second.
