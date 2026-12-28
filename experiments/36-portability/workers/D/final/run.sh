run_target() {
    local target=$1 prefix=$2 stem=$3 parent=$4 dumper=$5
    echo "$target trial $(date +%s.%N)" >>log
    python3 ../../../bench/trial.py "$target" "../$parent/$stem.S" "../dual/$stem.S" "../active/$stem.S" "$stem.S" --cpu 3 >"${prefix}trial1" 2>&1
    echo "trial exit $? proof $(date +%s.%N)" >>log
    ../../../../../.lake/e35env/bin/python ../../../pilot/loop.py "build/$target/bench0" "../$parent/$stem.json" >"${prefix}proof1" 2>&1
    echo "proof exit $? disassembly $(date +%s.%N)" >>log
    for placement in 0 32; do
        "$dumper" -d --disassemble=publish "build/$target/bench$placement" >"${prefix}dis$placement" 2>&1
        echo "disassembly $placement exit $?" >>log
    done
}
run_target x86_64 '' x86 tune objdump
run_target aarch64 port. arm base aarch64-linux-gnu-objdump
