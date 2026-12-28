for target in x86_64 aarch64; do
  case "$target" in
    x86_64) arch=x86; step=../shift/step.rs; map=../shift/x86.json; dump=objdump ;;
    aarch64) arch=arm; step=../base/second.rs; map=../base/arm.json; dump=aarch64-linux-gnu-objdump ;;
  esac
  python3 ../../../bench/trial.py "$target" "$step" ../dual/seed.rs ../active/fold.rs publish.rs --cpu 2 >"$arch.trial" 2>&1
  echo "$arch trial $?" >>status
  if test -f "build/$target/bench0"; then
    ../../../../../.lake/e35env/bin/python ../../../pilot/loop.py "build/$target/bench0" "$map" >"$arch.check" 2>&1
    echo "$arch step $?" >>status
    for offset in 0 32; do
      "$dump" -d --disassemble=publish "build/$target/bench$offset" >"$arch.$offset.dis" 2>&1
      echo "$arch inspection $offset $?" >>status
    done
  fi
done
