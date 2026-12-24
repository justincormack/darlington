from shared import *
for a in 'BC':
    root=W/a
    root.mkdir(exist_ok=True)
    export(manifest()[0],root/'upstream')
    sync(root/'upstream',root/'ship')
    shutil.copy(E/'brief.txt',root)
    shutil.copy(E/'patches/skip.patch',root)
    apply(root/'ship',[root/'skip.patch'])
    dump(root/'input.json',dict(step=0,paths=[],message='Initial setup'))
    (root/'delta.patch').write_text('')
