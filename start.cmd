@echo off
chcp 936 >nul
title notice-demo 启动台
cd /d "%~dp0"

rem 优先用 Windows Python launcher（py -3），没有则用 PATH 里的 python
set "PY=python"
where py >nul 2>&1 && set "PY=py -3"

echo ==========================================
echo   notice-demo  启动台
echo   校园通知行动项提取 + 截止冲突检测
echo ==========================================
echo.
echo   Python: %PY%
echo.
echo   [1] 网页版   答辩演示用（零依赖，localhost:8000）
echo   [2] 标注台   Streamlit，逐字段标注攒评测集
echo   [3] 命令行   读取 notices/ 输出报告 + JSON
echo   [4] 自测     运行 unittest + 数据库自测
echo   [0] 退出
echo.
set /p "CHOICE=请选择 [0-4]: "

if "%CHOICE%"=="1" goto web
if "%CHOICE%"=="2" goto review
if "%CHOICE%"=="3" goto cli
if "%CHOICE%"=="4" goto test
if "%CHOICE%"=="0" goto end
echo.
echo 无效选择，请重新运行。
goto end

:web
echo.
echo 启动网页版 ... 浏览器打开 http://localhost:8000
%PY% app.py 8000
goto end

:review
echo.
%PY% -c "import streamlit" >nul 2>&1
if errorlevel 1 (
  echo 未检测到 streamlit，先安装（仅标注台需要）:
  echo   %PY% -m pip install streamlit
  echo.
  pause
  goto end
)
echo 启动标注台 ... 浏览器会自动打开
%PY% -m streamlit run tools\review_app.py
goto end

:cli
echo.
%PY% main.py
goto end

:test
echo.
echo === unittest ===
%PY% -m unittest discover tests -v
echo.
echo === 数据库自测 ===
%PY% db.py
goto end

:end
echo.
pause
