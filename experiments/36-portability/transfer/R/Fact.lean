theorem split (i m n : Nat) (limits : m ≤ n ∧ n ≤ 4097) (h : i < n) :
    (i < m ∨ (m ≤ i ∧ i < n)) ∧ (i+1)%8192 = i+1 := by omega
