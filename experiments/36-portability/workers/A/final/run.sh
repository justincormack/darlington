for target in x86_64 aarch64; do
  if [ "$target" = x86_64 ]; then
    step=../shift/step.rs; name=x86; map=../shift/x86.json; dump=objdump
  else
    step=../base/second.rs; name=arm; map=../base/arm.json; dump=aarch64-linux-gnu-objdump
  fi
  python3 ../../../bench/trial.py "$target" "$step" ../dual/seed.rs ../active/fold.rs publish.rs --cpu 1 > "$name.trial" 2>&1
  echo "$name trial $?" >> status
  if [ -e "build/$target/bench0" ]; then
    ../../../../../.lake/e35env/bin/python ../../../pilot/loop.py "build/$target/bench0" "$map" > "$name.check" 2>&1
    echo "$name check $?" >>status
    for offset in 0 32; do
      "$dump" -d --disassemble=publish "build/$target/bench$offset" > "$name.$offset.dis" 2>&1
      echo "$name disassembly $offset $?" >> status
    done
  fi
  date +%s.%N >>log
done
