@echo off
chcp 65001 >nul
echo ============================================
echo   TransFloat — 打包构建脚本
echo ============================================
echo.

cd /d "%~dp0"

echo [1/2] 清理旧构建...
if exist "dist\TransFloat.exe" del /q "dist\TransFloat.exe"
if exist "build" rmdir /s /q "build"
if exist "TransFloat.spec" del /q "TransFloat.spec"

echo [2/2] PyInstaller 打包中...
call venv\Scripts\python.exe -m PyInstaller ^
    --onefile ^
    --windowed ^
    --name TransFloat ^
    --add-data "dict/error_terms.json;dict" ^
    --add-data "config/settings.json;config" ^
    --clean ^
    main.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo 打包失败! 请检查错误信息。
    pause
    exit /b 1
)

echo.
echo ============================================
echo   打包完成!
echo   文件位置: dist\TransFloat.exe
echo ============================================
pause
