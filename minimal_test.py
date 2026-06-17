# -*- coding: utf-8 -*-
# 最小测试版本
import sys
import os

print("Python:", sys.version)
print("Platform:", sys.platform)
print("CWD:", os.getcwd())

try:
    import tkinter as tk
    print("✓ tkinter OK")
except Exception as e:
    print(f"✗ tkinter: {e}")

try:
    import ast
    print("✓ ast OK")
except Exception as e:
    print(f"✗ ast: {e}")

print("\nDone")
input("Press Enter to exit...")
