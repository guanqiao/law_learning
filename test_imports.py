import sys
print("Python version:", sys.version)

# 检查是否能导入核心模块
try:
    import tkinter as tk
    print("✓ tkinter OK")
except Exception as e:
    print(f"✗ tkinter failed: {e}")

try:
    from tkinter import ttk, messagebox, scrolledtext
    print("✓ tkinter submodules OK")
except Exception as e:
    print(f"✗ tkinter submodules failed: {e}")

# 检查 app 包
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from app.data import QUESTIONS, KNOWLEDGE_POINTS, MEMORY_CARDS, SUBJECTS
    print(f"✓ app.data OK - {len(SUBJECTS)} subjects, {sum(len(v) for v in QUESTIONS.values())} questions")
except Exception as e:
    print(f"✗ app.data failed: {e}")

try:
    from app.core import DataManager, ProgressManager, AppState
    print("✓ app.core OK")
except Exception as e:
    print(f"✗ app.core failed: {e}")

try:
    from app.ui import theme, base_page, main_frame
    print("✓ app.ui OK")
except Exception as e:
    print(f"✗ app.ui failed: {e}")

print("\n所有检查完成")
