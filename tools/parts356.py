"""Read the unaltered R35.6 web resources. Transport-size pieces stay in Git only."""
from pathlib import Path


def read(root: Path, path: str) -> bytes:
    root = root.resolve()
    target = (root / path).resolve()
    if not target.is_relative_to(root) or '..' in Path(path).parts or Path(path).is_absolute():
        raise ValueError('outside the R35.6 drawing folder')
    if target.is_file():
        return target.read_bytes()
    directory = (root / 'chunks' / path).resolve()
    if not directory.is_relative_to(root) or not directory.is_dir():
        raise FileNotFoundError(path)
    values = []
    for i, part in enumerate(sorted(directory.iterdir())):
        if part.name != f'{i:03d}.part' or not part.resolve().is_relative_to(root):
            raise ValueError(f'invalid piece in {path}')
        values.append(part.read_bytes())
    if not values:
        raise FileNotFoundError(path)
    return b''.join(values)
