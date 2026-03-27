@ECHO OFF
REM pdfstacker Windows launcher
REM Activates the conda base environment and runs stack.py.
REM
REM Usage:
REM   pdfstack.bat <input.pdf> <output.pdf> <percent> [--skip-pages N,M,...]
REM
REM Example:
REM   pdfstack.bat paper.pdf paper_mobile.pdf 50
REM   pdfstack.bat paper.pdf paper_mobile.pdf 50 --skip-pages 3,7

SET scriptdir=%~dp0

call conda activate base
call python "%scriptdir%stack.py" %*
