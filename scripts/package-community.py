"""Package prebuilt community binaries and verified upstream data; Python 3.11+."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import zipfile

p = argparse.ArgumentParser()
p.add_argument('--binaries', type=Path, required=True)
p.add_argument('--data', type=Path, required=True)
p.add_argument('--output', type=Path, required=True)
p.add_argument('--validation', type=Path, required=True)
p.add_argument('--version', default='v3.1.0-community.2')
a = p.parse_args()
repo = Path(__file__).resolve().parent.parent
def git(*args):
    return subprocess.check_output(['git', '-c', f'safe.directory={repo}', '-C', str(repo), *args])
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
head = git('rev-parse', 'HEAD').decode().strip()
validation = json.loads(a.validation.read_text(encoding='utf-8-sig'))
if not validation['testsPassed'] or validation['inputBridgeIncluded']:
    raise SystemExit('A tested public fork build is required.')
if git('diff', validation['head'], 'HEAD', '--', 'src', 'proxy', 'crates', 'examples', 'Cargo.toml'):
    raise SystemExit('Rust source changed since the validated build.')
if sha(a.binaries / 'dxgi.dll').upper() != validation['dllSha256'].upper():
    raise SystemExit('DLL differs from validated build.')
provenance = json.loads((a.data / 'PROVENANCE.json').read_text(encoding='utf-8-sig'))
for entry in provenance['files']:
    if sha(a.data / entry['file']) != entry['sha256']:
        raise SystemExit('Upstream data provenance mismatch: ' + entry['file'])
name = f'Menyoo-DX12-{a.version}-Windows-x64'
stage = a.output / name
if stage.exists(): raise SystemExit('Output staging folder exists; select a new output directory.')
stage.mkdir(parents=True)
def copy(source, relative):
    target = stage / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, target)
for name2 in ('dxgi.dll', 'menyoo-preview.exe'): copy(a.binaries / name2, name2)
for name2 in ('Install-Menyoo.cmd', 'LICENSE', 'LICENSE-GPL-3.0.txt'):
    copy(repo / name2, name2)
copy(repo / 'scripts/install.ps1', 'scripts/install.ps1')
for folder in ('config', 'docs'):
    for path in (repo / folder).rglob('*'):
        if path.is_file(): copy(path, path.relative_to(repo))
copy(repo / 'config/menyooConfig.example.ini', 'menyooStuff/menyooConfig.ini')
for folder in ('languages', 'scripts'):
    for path in (repo / 'config' / folder).rglob('*'):
        if path.is_file(): copy(path, Path('menyooStuff') / folder / path.relative_to(repo / 'config' / folder))
for entry in provenance['files']: copy(a.data / entry['file'], Path('menyooStuff') / entry['file'])
rvas_path = stage / 'menyooStuff/rvas.json'
rvas = json.loads(rvas_path.read_text(encoding='utf-8-sig'))
rvas['globals'].update(inv_pay_currency='0x2ee6090', current_character_idx='0x98f78b4')
rvas_path.write_text(json.dumps(rvas, indent=2)+'\n', encoding='utf-8')
copy(rvas_path, 'config/rvas.json')
copy(a.data / 'names.json', 'config/names.json')
for folder in ('Outfits', 'Vehicles', 'Spooner', 'Maps', 'Sounds', 'Fonts', 'Captures', 'plugins'):
    (stage / 'menyooStuff' / folder).mkdir(exist_ok=True)
(stage / 'Uninstall-Menyoo.cmd').write_text('@echo off\npowershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\\install.ps1" -Uninstall\npause\n', encoding='ascii', newline='\r\n')
(stage / 'Preview-Menu.cmd').write_text('@echo off\npowershell.exe -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\\install.ps1" -LaunchPreview\n', encoding='ascii', newline='\r\n')
quick = (repo / 'docs/COMMUNITY_INSTALL.md').read_text(encoding='utf-8')
(stage / 'START-HERE.txt').write_text(quick, encoding='utf-8')
notice = '''COMMUNITY FORK NOTICES
Upstream Menyoo DX12: joeplenty/menyoo-dx12.
Numbered pages/search/favourites: thyaguster, upstream PR 15.
Cash/bank backport: TrademarkPoIicy, upstream PR 7, e4c2d8216b181ae97dae0d2e2a2c2c9bab4e38d6.
XInput menu-input adaptation: based on TrademarkPoIicy's upstream PR 6, a1c605ae9c92b66b994e74821970f0adb2018334.
Upstream supplies an MIT LICENSE; core Cargo.toml declares GPL-3.0-or-later
and menu.rs credits MAFINS's GPL-3.0 MenyooSP. Both notices are included;
existing upstream declarations and attribution are preserved.
JSON tables and preview images originate from upstream's verified v3.1.0
release. The two additive cash offsets are from PR 7 for game build 1.0.2.1.
Matching source and Cargo.lock are provided in the separate Source ZIP.
Dependencies are pinned by Cargo.lock; source/individual licenses are available
from their crates.io packages. System Windows libraries are not bundled.
No game, runner, personal saves or host-side input patches are distributed.
'''
(stage / 'THIRD-PARTY-NOTICES.txt').write_text(notice, encoding='utf-8')
build = {'fork': 'https://github.com/thyaguster/menyoo-dx12', 'version': a.version,
         'sourceCommit': head, 'rustBuildCommit': validation['head'],
         'toolchain': 'Rust 1.98.1, x86_64-pc-windows-msvc, optimized release',
         'testsPassed': validation['testsCount'], 'inputBridgeIncluded': False,
         'xinputMenuFixIncluded': validation.get('xinputMenuFixIncluded', False),
         'upstreamData': provenance, 'gameBuild': '1.0.2.1',
         'cashFixCommit': 'e4c2d8216b181ae97dae0d2e2a2c2c9bab4e38d6',
         'cashAddedOffsets': {'inv_pay_currency': '0x2ee6090', 'current_character_idx': '0x98f78b4'},
         'files': {path.relative_to(stage).as_posix(): sha(path) for path in stage.rglob('*') if path.is_file()}}
(stage / 'BUILD-INFO.json').write_text(json.dumps(build, indent=2)+'\n', encoding='utf-8')
zip_path = a.output / f'{name}.zip'
with zipfile.ZipFile(zip_path, 'x', zipfile.ZIP_DEFLATED) as z:
    for path in stage.rglob('*'):
        if path.is_file(): z.write(path, f'{name}/{path.relative_to(stage).as_posix()}')
source_zip = a.output / f'Menyoo-DX12-{a.version}-Source.zip'
source = git('archive', '--format=zip', f'--prefix=Menyoo-DX12-{a.version}-Source/', 'HEAD')
source_zip.write_bytes(source)
with zipfile.ZipFile(source_zip, 'a', zipfile.ZIP_DEFLATED) as z:
    prefix = f'Menyoo-DX12-{a.version}-Source/'
    z.write(repo / 'Cargo.lock', prefix + 'Cargo.lock')
    z.writestr(prefix + 'BUILD-RELEASE.txt', 'Windows x64: install Rust 1.98.1 and Visual Studio C++ Build Tools.\nFrom this source folder:\ncargo +1.98.1 test --locked --release --workspace --lib --target x86_64-pc-windows-msvc -- --test-threads=1\ncargo +1.98.1 build --locked --release --workspace --target x86_64-pc-windows-msvc\nBinaries: target/x86_64-pc-windows-msvc/release.\nFor the data package see BUILD-INFO.json in the Windows ZIP and scripts/package-community.py.\n')
for path in (zip_path, source_zip):
    with zipfile.ZipFile(path) as z:
        if z.testzip(): raise SystemExit('ZIP verification failed: ' + str(path))
(a.output / 'SHA256SUMS.txt').write_text(''.join(f'{sha(path)}  {path.name}\n' for path in (zip_path, source_zip)), encoding='ascii')
print(json.dumps({'stage': str(stage), 'windowsZip': str(zip_path), 'sourceZip': str(source_zip), 'checksums': str(a.output / 'SHA256SUMS.txt')}, indent=2))
