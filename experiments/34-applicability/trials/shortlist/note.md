I saved the supplied 23 candidates unchanged at 6.60 s. Reviewing the four modules also found west.green.t, whose call uses an id of the update kernel. I selected six pack calls on profiles 0 and 2 and four update calls on profile 0. For each I checked the profile and argument producer, using library.apply for validation with four explicit paths across seal and six inferred paths. The smallest remaining unrestricted capacity was 32799. Every selected update uses stride 16.

Of the original candidates I excluded four strict arenas, two repeat schedules, two observers and six calls outside the predicted gain profiles. I used the supplied performance expectations without benchmarking, so I could miss small changes on the omitted profiles.

Elapsed time to final.json was 18.38 s. Of this, about 7 s went to finding candidates, 2 s to choosing profiles and filtering and 9 s to recording and checking witnesses. The latter steps overlapped and are estimates. choose.py measured 0.0091 s of process CPU including imports, excluding interpreter startup and the brief shell commands. I ran PYTHONPATH=. python3 -B trials/shortlist/choose.py from the experiment directory. The script requires final.json to be absent.

A size listing with wc -c corpus/*.json unintentionally included byte counts of dev.json and edges.json. I did not inspect or use their contents.
