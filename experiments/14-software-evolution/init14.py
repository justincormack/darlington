from replay import *
for arm in 'BC':
    root=W/arm
    root.mkdir(exist_ok=True)
    shutil.copytree(E/'patches',root/'edits',dirs_exist_ok=True)
    for name in ['policy.py','rationale.md']:
        shutil.copy(E/'maintainers'/arm/name,root)
    shutil.copy(E/'brief.txt',root)
