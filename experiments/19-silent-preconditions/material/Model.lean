namespace Matcher

-- Abstract observation of an enabled local exclude on accessible trees.
-- A marker may exist without providing an effective exclude.
structure Entry where
  present : Bool
  excludes : Bool
  nested : excludes = true → present = true

def classify (probe : Bool) (d : Entry) : Option Unit :=
  if probe && d.present then some () else none

def reference (enabled : Bool) (d : Entry) : Bool :=
  enabled && d.excludes

def localMatcher (enabled probe : Bool) (d : Entry) : Bool :=
  if (classify probe d).isNone then false else reference enabled d

theorem equivalent (enabled probe : Bool) (d : Entry)
    (queried : enabled = true → probe = true) :
    localMatcher enabled probe d = reference enabled d := by
  obtain ⟨p, x, h⟩ := d
  cases enabled <;> cases probe <;> cases p <;> cases x <;>
    simp_all [localMatcher, classify, reference]

theorem oldProducer (rules enabled : Bool) (d : Entry) :
    localMatcher enabled (rules || enabled) d = reference enabled d := by
  apply equivalent
  intro h
  simp [h]

#print axioms equivalent
#print axioms oldProducer
end Matcher
