# Local directory matcher contract

The empty local exclude matcher on a missing file type is justified
only when local excludes are disabled or a probe actually ran and
ruled out the marker. On stable accessible trees, a missing marker
also rules out the nested exclude file. A skipped lookup supplies
no such fact. The old child producer established the probe condition
whenever local excludes were enabled. Check the producer at upgrades.
