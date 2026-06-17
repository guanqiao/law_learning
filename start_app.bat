@echo off
echo Starting Law Exam App...
echo Python Path:
where python
echo.
echo Running from: %cd%
echo.
python main.py
echo Exit code: %errorlevel%
pause