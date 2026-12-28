import Base
namespace Pilot

theorem ok0 (f : Frame) (h : Admissible f) : Spec f (rawRun f) :=
  run_correct f h

end Pilot
