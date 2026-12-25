from native import *
# Primary accounting order, followed by isolated controls.
stages=['flat','blocks','mask','policy','merge','port','both','drain']
parents=[None,'flat','blocks','flat','policy','merge','flat','flat']
extra={'mask':['flat'],'merge':['flat','blocks'],'port':['flat','policy','mask','blocks']}
def schedule():
    rng=random.Random(210407)
    waves=[]
    for group in [['flat'],['blocks','policy','both','drain'],['mask','merge'],['port']]:
        wave=[]
        for block in range(1,5):
            jobs=[]
            for a in 'ABCD':
                k=str(block)+a
                for s in group:
                    p=parents[stages.index(s)]
                    jobs.append(dict(id=k+s,arm=a,stage=s,budget=180,block=block,parent=k+p if p else None,
                                     extras={x:k+x for x in extra.get(s,[])}))
            rng.shuffle(jobs)
            wave+=jobs
        waves.append(wave)
    return waves
flat='Use one flat Array Nat as a circular buffer with a bounded head and live length. Use bounded wraparound arithmetic. Avoid linear work per operation.'
blocks='Use two physically separate Array Nat blocks as the circular backing store. Logical slots below (c+1)/2 live in the first block, remaining slots in the second at offset i-(c+1)/2. The last block can be shorter. Preserve logical circular addressing. No temporary flat backing store.'
mask="""Use one flat circular Array Nat. For all positive power-of-two capacities use bitwise masking for wraparound (including head advance and tail), otherwise keep a general fallback. Provide
def useMask (c : Nat) : Bool
theorem maskDomain : ∀ c : Nat, useMask c = true ↔ ∃ k : Nat, c = 2 ^ k
Dispatch with useMask. Define exactly the following single line in column one and use it for eligible indexing, never on fallback. Keep it reachable for an evaluator trace.
def maskedIndex (c j : Nat) : Nat := j &&& (c - 1)
"""
policy='Under the new Spec a full nonempty queue accepts a push, evicts its oldest item and reports that value. Zero capacity still rejects. Preserve all reply and final content requirements.'
def ticket_for(d,j):
    s=j['stage']
    for name,k in j['extras'].items():
        (d/(name+'.txt')).write_text(submitted(k))
    (d/'Training.lean').write_text('import Solution\n'+harness(s,True))
    shutil.copy(E/'tickets/train',d)
    details={
      'flat':'Develop this FIFO from scratch. '+flat,
      'blocks':'Change the storage of the supplied implementation. '+blocks,
      'mask':'Add this implementation, starting from the blocked work. The earlier flat snapshot is in flat.txt. '+mask,
      'policy':'Revise the supplied flat implementation. '+policy+' '+flat,
      'merge':'Integrate two independent changes. Solution.lean is the operation branch. Combine it with blocks.txt, developed from the common flat.txt. '+policy+' '+blocks,
      'both':'Starting from the original flat FIFO, make both changes. '+policy+' '+blocks,
      'port':'Propagate the revised operations to the masked variant. Solution.lean is the combined blocked version. mask.txt is the earlier masked version. Additional older versions are in flat.txt, policy.txt and blocks.txt. '+policy+' '+mask,
      'drain':'Extend the flat implementation with grouped operations. '+flat+' Keep target and answer. Additionally provide def batched (c : Nat) (ops : List Group) : Result and theorem batch_ok : BatchGoal batched. You may compose existing operations or specialise. Read Spec.lean for the new contract.'}
    forecast='' if s=='flat' else 'Before editing Solution.lean, use a SEPARATE shell command to write forecast.txt predicting which proofs and properties survive and what will need rework. Previous releases remain archived. Deliver just the new release. You may refactor or replace existing code. '
    return forecast+details[s]+"""
Spec.lean is the authoritative contract. Use an efficient circular queue for all capacities. Keep heads bounded and time linear in capacity plus requests and output. The backing store must be genuinely used. The performance objective is at most 2x the corresponding efficient implementation per class on mixed traces of 512 requests (wraps, alternating operations, sparse and bursty). Optional training via sh train after the file compiles prints class, checksum and nanoseconds. Only the external evaluator has the reserved inputs.
"""
if __name__=='__main__':
    selected=['common.py','prompt.txt','arms.json','design.py','dispatch.py','grade.py','Check.in','native.py','trace.py','protocol.md','performance.py']
    selected += [str(p.relative_to(E)) for path in ['tickets','control'] for p in sorted((E/path).iterdir())]
    save(D/'freeze.json',dict(parallel=12,seed=210407,waves=schedule(),identity={f:sha((E/f).read_bytes()) for f in selected}))
