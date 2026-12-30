"""Transform an owner-only reader to use a root-owned, read-only checkout.

The caller supplies the checkout path; this module neither installs code nor
restarts services. Validate the checkout separately before applying output.
"""
from __future__ import annotations

import re
from pathlib import PurePosixPath


def patch_owner_reader(source: str, checkout: str) -> str:
    if not isinstance(source, str) or not isinstance(checkout, str):
        raise ValueError("source and checkout must be text")
    path = PurePosixPath(checkout)
    if (not path.is_absolute() or str(path) != checkout or '..' in path.parts
            or not re.fullmatch(r"/[A-Za-z0-9_./-]+", checkout)):
        raise ValueError("invalid checkout path")
    pattern = r'^WS_D323_CODE = "[^"\n]+"$'
    if len(re.findall(pattern, source, flags=re.MULTILINE)) != 1:
        raise ValueError("unexpected reader source")
    source = re.sub(pattern, lambda _: 'WS_D323_CODE = "' + checkout + '"',
                    source, count=1, flags=re.MULTILINE)
    for old, new in (("root.st_uid != owner", "root.st_uid != 0"),
                     ("stat.S_IMODE(root.st_mode) != 0o700", "stat.S_IMODE(root.st_mode) != 0o755"),
                     ("script.st_uid != owner", "script.st_uid != 0")):
        if source.count(old) != 1:
            raise ValueError("unexpected reader ownership guard")
        source = source.replace(old, new, 1)
    compile(source, "<patched-reader>", "exec")
    return source
