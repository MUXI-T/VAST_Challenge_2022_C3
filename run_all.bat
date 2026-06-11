@echo off
REM ==========================================================
REM work4 · VAST Challenge 2022 MC3 · 统一流水线入口（Windows）
REM
REM 两条链路：
REM   1) 全量重跑：data-cleaning 6 个 step 脚本 + visualization/build_data.py
REM   2) 仅前端刷新：仅跑 visualization/build_data.py（数据已就绪）
REM
REM 用法（在仓库根目录）：
REM   run_all.bat                :: 全量重跑（等价于 make all）
REM   run_all.bat frontend       :: 仅刷新前端 JSON（等价于 make frontend）
REM   run_all.bat serve          :: 仅启动本地 HTTP 服务（等价于 make serve）
REM   run_all.bat clean          :: 清空前端 JSON 与截图缓存（等价于 make clean）
REM ==========================================================

setlocal

set "ROOT=%~dp0"
if "%ROOT:~-1%"=="\" set "ROOT=%ROOT:~0,-1%"

if "%~1"=="" goto :all
if /I "%~1"=="all" goto :all
if /I "%~1"=="frontend" goto :frontend
if /I "%~1"=="serve" goto :serve
if /I "%~1"=="clean" goto :clean

echo [run_all] Unknown target: %~1
echo [run_all] Valid targets: all / frontend / serve / clean
exit /b 1

:all
echo ==========================================================
echo [run_all] Stage 1/3  Data cleaning (step1 ~ step6)
echo ==========================================================
pushd "%ROOT%\data-cleaning"
call python scripts\step1_static_tables.py || goto :err
call python scripts\step2_financial_journal.py || goto :err
call python scripts\step3_status_logs.py || goto :err
call python scripts\step4_job_transitions.py || goto :err
call python scripts\step5_checkin_journal.py || goto :err
call python scripts\step6_employer_metrics.py || goto :err
popd

echo ==========================================================
echo [run_all] Stage 2/3  Build visualization data
echo ==========================================================
call python "%ROOT%\visualization\build_data.py" || goto :err

echo ==========================================================
echo [run_all] Stage 3/3  Done
echo ==========================================================
echo [run_all] Next: run "run_all.bat serve" to open the page in a browser.
exit /b 0

:frontend
echo ==========================================================
echo [run_all] Build visualization data only
echo ==========================================================
call python "%ROOT%\visualization\build_data.py" || goto :err
echo [run_all] Done.
exit /b 0

:serve
echo ==========================================================
echo [run_all] Starting local HTTP server (port 8765)
echo ==========================================================
echo [run_all] Open: http://localhost:8765/visualization/index.html
echo [run_all] Press Ctrl+C to stop.
pushd "%ROOT%"
start "work4-server" /B cmd /c "python -m http.server 8765"
popd
exit /b 0

:clean
echo ==========================================================
echo [run_all] Cleaning generated data (not removing source CSVs)
echo ==========================================================
if exist "%ROOT%\visualization\data" (
    del /Q "%ROOT%\visualization\data\*.json" 2>nul
)
if exist "%ROOT%\visualization\screenshots" (
    del /Q "%ROOT%\visualization\screenshots\*.png" 2>nul
)
echo [run_all] Done. Run "run_all.bat all" to regenerate.
exit /b 0

:err
echo.
echo [run_all] FAILED. See traceback above.
exit /b 1
