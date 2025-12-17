@echo off
chcp 65001 > nul
echo ========================================
echo Auto Clicker Sushi - EXE ビルドスクリプト
echo ========================================
echo.

REM Python確認
python --version > nul 2>&1
if errorlevel 1 (
    echo [エラー] Pythonがインストールされていません。
    echo Pythonをインストールしてください。
    pause
    exit /b 1
)

echo [1/4] 必要なパッケージをインストール中...
pip install pynput pyinstaller --quiet

echo [2/4] EXEファイルを生成中...
pyinstaller --onefile --windowed --name "auto_clicker_sushi" --icon=NONE auto_clicker.py

echo [3/4] クリーンアップ中...
rmdir /s /q build 2>nul
del /q auto_clicker_sushi.spec 2>nul

echo [4/4] ZIPパッケージを作成中...
if exist auto_clicker_sushi_v1_0_0.zip del /q auto_clicker_sushi_v1_0_0.zip
powershell -Command "Compress-Archive -Path 'dist\auto_clicker_sushi.exe', 'README.txt' -DestinationPath 'auto_clicker_sushi_v1_0_0.zip' -Force"

echo.
echo ========================================
echo ビルド完了！
echo.
echo 生成されたファイル:
echo   - dist\auto_clicker_sushi.exe
echo   - auto_clicker_sushi_v1_0_0.zip
echo ========================================
echo.

pause
