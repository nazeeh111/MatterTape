"""Make an arXiv source archive and compile its exact contents with pdfLaTeX."""
from gzip import GzipFile
from io import BytesIO
from pathlib import Path
import os
import subprocess
import tarfile
import tempfile

here = Path(__file__).resolve().parent
root = here.parent
source = (here/'main.tex').read_bytes()
archive = here/'source.tar.gz'
with archive.open('wb') as f, GzipFile(fileobj=f, filename='', mode='wb', mtime=0) as gz:
    with tarfile.open(fileobj=gz, mode='w', format=tarfile.USTAR_FORMAT) as tar:
        info = tarfile.TarInfo('main.tex')
        info.size = len(source)
        info.mode = 0o644
        tar.addfile(info, BytesIO(source))

output = root/'output'/'pdf'/'paper.pdf'
output.parent.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory(dir=root, prefix='tmp-typeset-', ignore_cleanup_errors=True) as folder:
    work = Path(folder)
    with tarfile.open(archive, 'r:gz') as tar:
        assert tar.getnames() == ['main.tex']
        bundled = tar.extractfile('main.tex').read()
        assert bundled == source
        (work/'main.tex').write_bytes(bundled)
    env = dict(os.environ, SOURCE_DATE_EPOCH='1797033600', FORCE_SOURCE_DATE='1', TZ='UTC')
    for i in range(2):
        subprocess.run(['pdflatex', '-no-shell-escape', '-halt-on-error',
                        '-interaction=nonstopmode', 'main.tex'], cwd=work, check=True, env=env)
    log = (work/'main.log').read_text(errors='replace')
    warnings = [line for line in log.splitlines() if
                'Overfull' in line or 'undefined' in line or 'multiply defined' in line
                or 'Rerun to get' in line or 'Missing character:' in line]
    if warnings:
        raise SystemExit('\n'.join(warnings))
    output.write_bytes((work/'main.pdf').read_bytes())
print('Wrote', archive.name, 'and', output.relative_to(root))
