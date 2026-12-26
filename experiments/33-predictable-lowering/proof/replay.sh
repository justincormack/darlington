#!/bin/sh
set -eu
cd "$(dirname "$0")"
solver=../../../.lake/e31env/bin/python
python3 -c 'import sys; sys.exit(not __debug__)'
"$solver" -c 'import sys; sys.exit(not __debug__)'
sha256sum -c freeze.sha256
python3 deliver.py
python3 probes.py inherited
python3 probes.py faults
python3 sample.py
python3 changes.py replay base alloc even
python3 tables.py replay base alloc even
"$solver" diagnostic.py
"$solver" diagnostic.py alloc
python3 audit.py
python3 ledger.py
