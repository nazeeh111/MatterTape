"""Rebuild every reference part in one Python process."""
from pathlib import Path
import json
from compiler import emit

if __name__ == '__main__':
    for name in ('fixture', 'exact', 'ring', 'holdout', 'repeat'):
        root = 'exact' if name == 'repeat' else name
        print('Generating', name, flush=True)
        emit(json.loads(Path('specs', root+'.json').read_text()), Path('builds', name),
             repeat=name == 'repeat', cad=True)
