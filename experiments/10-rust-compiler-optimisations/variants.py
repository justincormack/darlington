from pathlib import Path

HERE=Path(__file__).resolve().parent


def change(d,variant):
    src=d/'src'
    if variant in ['scalar','lanes','pairs']:
        f=src/'reduction.rs'
        text=f.read_text()
        f.write_text((HERE/(variant+'.rs')).read_text()+'\n'+text[text.index('#[inline]',1):])
    elif variant in ['visit','split','equal','checked','assume']:
        f=src/'borrowed.rs'
        text=f.read_text().replace('{once, produce, scan}', '{produce, scan}')
        start=text.index('            Message::External([first, second]) =>')
        end=text.index('\n        }\n        true',start)
        helper=(HERE/'split.rs').read_text()
        if variant=='visit':
            a=helper.index('    let valid')
            b=helper.index('        return false;')
            helper=helper[:a]+"""    let mut ids = positions([first, second]);
    if !ids.all(|i| i < cells.len()) {
"""+helper[b:]
        if variant=='equal':
            helper=helper.replace('    let mut visit', '''    // Give both slices the same explicit bound.
    let seen = &mut seen[..cells.len()];
    let mut visit''')
        if variant in ['checked','assume']:
            helper=(HERE/'checked.rs').read_text()
            if variant=='assume':
                helper=helper.replace('                    if !seen[i]', '''                    // SAFETY: new validated this same immutable word with
                    // this decoding against the length of this exclusive slice.
                    // commit cannot receive another slice or other words.
                    debug_assert!(i < cells.len());
                    unsafe { std::hint::assert_unchecked(i < cells.len()) };
                    if !seen[i]''')
        arm='            Message::External(parts) => return apply_words(&mut self.0, *parts),'
        f.write_text(text[:start]+arm+text[end:]+'\n'+helper)
    else:
        raise ValueError(variant)
