import subprocess
import sys
import os

script_dir = os.path.dirname(os.path.abspath(__file__))
python_path = sys.executable

result = subprocess.run(
    [python_path, "main.py"],
    cwd=script_dir,
    capture_output=True,
    text=True,
    encoding='utf-8'
)

print("STDOUT:")
print(result.stdout)
print("\nSTDERR:")
print(result.stderr)
print("\nReturn code:", result.returncode)
