@echo off
chcp 65001 > nul

echo [1/3] Installing packages...
pip install -r requirements.txt
pip install pyinstaller

echo [2/3] Building with PyInstaller...
pyinstaller build.spec --noconfirm --distpath dist --workpath build_work

echo [3/3] Done.
if exist "dist\pdf_merge.exe" (
    echo SUCCESS: dist\pdf_merge.exe created.
) else (
    echo FAILED: check build output above.
)
pause
