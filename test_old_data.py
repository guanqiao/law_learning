# -*- coding: utf-8 -*-
"""
简化测试版本 - 使用旧数据文件
"""

import tkinter as tk
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 使用旧版数据
from data import QUESTIONS, KNOWLEDGE_POINTS, MEMORY_CARDS

print(f"Loaded: {sum(len(v) for v in QUESTIONS.values())} questions")

root = tk.Tk()
root.title("测试")
root.geometry("800x600")

tk.Label(root, text=f"题库加载成功！共 {sum(len(v) for v in QUESTIONS.values())} 题", font=("Arial", 14)).pack(pady=20)

root.mainloop()
