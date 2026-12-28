"""Run the same training protocol with the newly released distribution."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / 'bench'))
import run
from oracle import workload, N
run.workload=lambda *_: workload(35211,N//8)
run.main()
