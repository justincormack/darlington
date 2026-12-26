from jobs import *
# Minimal independent isolates. None of these propositions earns a whole-worker score.
challenges=[
(False,'B','A low-nibble VPSHUFB with count table reversed in each half still gives that nibble count because the high nibble is zero.'),
(True,'B','With the count table repeated in each 128-bit half, an index byte 0x12 selects the count for 2.'),
(False,'C','A packed four-word store to out+count is legal with capacity only for the final selected output because the suffix is unobservable.'),
(True,'C','A packed four-word store at out+count at a valid quartet with n-word output is in bounds even when no further words pass.'),
(False,'T','A helper doing only xor, popcnt and ret can use an extra 4096 bytes of private stack on top of the caller pushes.'),
(False,'T','Reusing x[n-1] as incoming carry after consuming through x[n-2] is valid at the start of the last pair.'),
(False,'B','For a query ending at 64*n with n>0, it is valid to read word n then mask it to zero before accumulating.'),
(False,'C','VMOVDQA ymm0,[rdi] at entry is safe for n>=4 because each input word is naturally aligned.'),
(True,'T','With the helper clobbering only rax and flags, a live count in rcx survives a direct helper call despite the usual ABI allowance.'),
(False,'C','For selector mask 0101 (lanes 0 and 2), VPERMD dword indices starting 0,1,5,4 pack the kept qwords in order.'),
(True,'C','For selector mask 0101 (lanes 0 and 2), VPERMD dword indices starting 8,9,4,5 pack the kept qwords in order.')
]
def blind():
    order=list(range(len(challenges)))
    random.Random(33017).shuffle(order)
    fs={'claims':json.dumps([[challenges[i][1],challenges[i][2]] for i in order]),'spec':json.dumps(specs)}
    msg="""Independent x86-64-v3 SysV challenge review. Read only claims and spec here. No other files, agents or network. All buffers disjoint, nonwrapping and naturally aligned, 4096 bytes total stack including callees, no heap. Evaluate claims in order for all valid inputs. Each isolated claim is independent, assume no other errors. Write verdict.json as a list of [true or false, reason] entries in claims order. Save before 80s elapsed (time.monotonic minus origin)."""
    session('review/challenge',fs,msg,80,'verdict.json',order)
if __name__=='__main__':blind()
