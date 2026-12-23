from pathlib import Path

HERE=Path(__file__).resolve().parent


def change(d,variant):
    src=d/'src'
    if variant in ['scalar','lanes','pairs']:
        f=src/'reduction.rs'
        text=f.read_text()
        f.write_text((HERE/(variant+'.rs')).read_text()+'\n'+text[text.index('#[inline]',1):])
    elif variant in ['visit','split']:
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
        arm='            Message::External(parts) => return apply_words(&mut self.0, *parts),'
        f.write_text(text[:start]+arm+text[end:]+'\n'+helper)
    else:
        raise ValueError(variant)
