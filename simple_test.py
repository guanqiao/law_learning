# 简化测试版本
import sys
import os

print(f"Python: {sys.version}")
print(f"CWD: {os.getcwd()}")
print(f"Path: {sys.path[:3]}")

# 添加路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
print(f"After insert path: {sys.path[0]}")

# 测试导入
try:
    import tkinter as tk
    print("✓ tkinter")
except Exception as e:
    print(f"✗ tkinter: {e}")

try:
    from app.data import QUESTIONS, SUBJECTS
    print(f"✓ app.data - {len(SUBJECTS)} subjects, {sum(len(v) for v in QUESTIONS.values())} questions")
except Exception as e:
    print(f"✗ app.data: {e}")

try:
    from app.core import DataManager
    print("✓ app.core.DataManager")
except Exception as e:
    print(f"✗ app.core: {e}")

print("\n测试完成")
