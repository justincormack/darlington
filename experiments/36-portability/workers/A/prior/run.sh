for name in x86 arm
do
    if [ "$name" = x86 ]; then target=x86_64; map=x86; dump=objdump
    else target=aarch64; map=port.control; dump=aarch64-linux-gnu-objdump
    fi
    date +%s.%N >>log
    python3 ../../../bench/trial.py "$target" ../base/step.rs ../dual/seed.rs ../active/fold.rs publish.rs --cpu 2 > "$name.trial" 2>&1
    echo "trial $?" > "$name.status"
    for n in 0 32; do
       "$dump" -d --disassemble=publish "build/$target/bench$n" > "$name.$n.dis" 2>&1
       echo "dump$n $?" >> "$name.status"
    done
    taskset -c 2 ../../../../../.lake/e35env/bin/python ../../../pilot/loop.py "build/$target/bench0" "../base/$map.json" > "$name.check" 2>&1
    echo "step $?" >> "$name.status"
    cat "$name.status" "$name.trial" "$name.0.dis" "$name.check"
done
