from pathlib import Path

HERE=Path(__file__).resolve().parent


def change(d,variant):
    src=d/'src'
    if variant.endswith('Edit'):
        original=variant.removesuffix('Edit')
        if original!='base':
            change(d,original)
        revise(src)
    elif variant=='joined':
        change(d,'equal')
        change(d,'dense')
    elif variant in ['scalar','lanes','pairs']:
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
    elif variant=='dense':
        f=src/'idiomatic.rs'
        old='    for row in cells.chunks_exact_mut(width) {'
        text=f.read_text()
        assert text.count(old)==1
        f.write_text(text.replace(old,"""    if step == 1 {
        for row in cells.chunks_exact_mut(width) {
            for x in row {
                *x = x.saturating_add(1);
            }
        }
        return;
    }
"""+old))
    elif variant=='share':
        f=src/'reduction.rs'
        f.write_text(f.read_text().replace('#[inline]', '#[inline(never)]',1))
    else:
        raise ValueError(variant)


def revise(src):
    # Change all three iterator idioms together in the same service revision.
    f=src/'reduction.rs'
    text=f.read_text()
    assert text.count('.iter().copied().fold(')==1
    f.write_text(text.replace('.iter().copied().fold(','.iter().fold(')
                 .replace('u64::wrapping_add)', '|a: u64, &x| a.wrapping_add(x))',1))

    f=src/'borrowed.rs'
    text=f.read_text().replace('.map(|&x| u32::from_le_bytes(x) as usize)',
                               '.copied().map(u32::from_le_bytes).map(|x| x as usize)')
    text=text.replace('words.iter().all(|&word| {\n            let i = u32::from_le_bytes(word) as usize;',
                      'words.iter().copied().map(u32::from_le_bytes).all(|id| {\n            let i = id as usize;')
    text=text.replace('for &word in words {\n            let i = u32::from_le_bytes(word) as usize;',
                      'for id in words.iter().copied().map(u32::from_le_bytes) {\n            let i = id as usize;')
    assert 'from_le_bytes(word)' not in text
    f.write_text(text)

    f=src/'idiomatic.rs'
    text=f.read_text()
    for indent,iterator in [(8,'row.iter_mut().step_by(usize::from(step))'),(12,'row')]:
        space=' '*indent
        old='for x in '+iterator+' {\n'+space+'    *x = x.saturating_add(1);\n'+space+'}'
        receiver='row.iter_mut()' if iterator=='row' else iterator
        text=text.replace(old,receiver+'.for_each(|x| *x = x.saturating_add(1));')
    assert 'for x in row' not in text
    f.write_text(text)
