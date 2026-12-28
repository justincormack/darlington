#!/bin/bash
set -eu
# Run from bench in a clean copy. The supplied score.sh refuses to replace CSV.
case "$1" in
baseline) bash score.sh baseline ../A/base.rs ../B/base.S ;;
search) bash score.sh search ../A/base.rs ../B/base.S \
    ../A/{continuous,deferred,repeat}/{one,two}.rs \
    ../B/{continuous,deferred,repeat}/{one,two}.S ;;
evolution) bash score.sh evolution ../A/base.rs ../B/base.S \
    ../A/continuous/madd.rs ../B/continuous/madd.S \
    ../A/continuous/layout.rs ../B/continuous/layout.S \
    ../A/caller/alias.rs ../B/caller/alias.S \
    ../A/replica/alias.rs ../B/replica/alias.S \
    ../A/continuous/{shift,madd_early,madd_limbs,madd_shared,madd_swap}.rs \
    ../B/continuous/{madd_first,madd_second}.S ;;
*) exit 2 ;;
esac
