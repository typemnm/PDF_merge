# -*- mode: python ; coding: utf-8 -*-
# PyInstaller spec for PDF Merge

from PyInstaller.utils.hooks import collect_all, collect_submodules

block_cipher = None

pypdf_datas,     pypdf_binaries,     pypdf_hiddenimports     = collect_all('pypdf')
pypdfium2_datas, pypdfium2_binaries, pypdfium2_hiddenimports = collect_all('pypdfium2')
pillow_datas,    pillow_binaries,    pillow_hiddenimports     = collect_all('PIL')

try:
    raw_datas, raw_binaries, raw_hiddenimports = collect_all('pypdfium2_raw')
except Exception:
    raw_datas, raw_binaries, raw_hiddenimports = [], [], []

# Python 3.14 + PyInstaller 호환 불가 PIL 플러그인 제외
# (_avif, _webp 등 선택적 이미지 포맷 — PDF 병합에 불필요)
EXCLUDE_PYD = ('_avif', '_webp', '_xcb', '_imagingtk')

def filter_binaries(binaries):
    return [
        (src, dst, typ) for src, dst, typ in binaries
        if not any(ex in src for ex in EXCLUDE_PYD)
    ]

pillow_binaries = filter_binaries(pillow_binaries)
pillow_hiddenimports = [
    m for m in pillow_hiddenimports
    if not any(ex in m for ex in EXCLUDE_PYD)
]

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=pypdf_binaries + pypdfium2_binaries + pillow_binaries + raw_binaries,
    datas=pypdf_datas + pypdfium2_datas + pillow_datas + raw_datas,
    hiddenimports=(
        pypdf_hiddenimports
        + pypdfium2_hiddenimports
        + pillow_hiddenimports
        + raw_hiddenimports
        + collect_submodules('pypdf')
        + collect_submodules('pypdfium2')
        + collect_submodules('PIL')
        + [
            'tkinter',
            'tkinter.ttk',
            'tkinter.filedialog',
            'tkinter.messagebox',
            'tkinter.simpledialog',
        ]
    ),
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'matplotlib', 'numpy', 'scipy', 'pandas', 'pytest',
        'PIL._avif', 'PIL._webp',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='pdf_merge',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
