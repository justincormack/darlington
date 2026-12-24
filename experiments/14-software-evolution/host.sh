#!/bin/bash
set -eu
{
date -u
uname -srm
grep PRETTY_NAME /etc/os-release
lscpu |grep -E 'Model name|Thread|Core\(s\)|^CPU\(s\)|^Architecture'
cat /sys/devices/system/cpu/cpu4/{topology/thread_siblings_list,cpufreq/scaling_governor}
rustc +1.99.1 -Vv
cargo +1.99.1 -V
ld --version|head -1
ldd --version|head -1
python3 --version
python3 -c 'import numpy;print(numpy.__version__)'
perf --version
git --version
} > data/host.txt
