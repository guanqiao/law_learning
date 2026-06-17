# -*- coding: utf-8 -*-
"""
2026法考辅助学习助手 - 简化测试版本
使用旧版数据文件
"""

import tkinter as tk
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 使用旧版数据
from data import QUESTIONS, KNOWLEDGE_POINTS, MEMORY_CARDS

print(f"Loaded: {sum(len(v) for v in QUESTIONS.values())} questions")

# 创建主窗口
root = tk.Tk()
root.title("2026法考辅助学习助手")
root.geometry("1200x800")

# 顶部标题栏
header = tk.Frame(root, bg="#2c5aa0", height=56)
header.pack(fill="x")
header.pack_propagate(False)
tk.Label(header, text="2026法考辅助学习助手", font=("Microsoft YaHei UI", 18, "bold"),
         fg="white", bg="#2c5aa0").pack(side="left", padx=20, pady=14)

# 内容区
content = tk.Frame(root, bg="white")
content.pack(fill="both", expand=True)

# 显示数据统计
tk.Label(content, text=f"题库数据加载成功！", font=("Microsoft YaHei UI", 14),
         bg="white").pack(pady=30)

stats_text = f"""
题库数量: {sum(len(v) for v in QUESTIONS.values())} 题
知识点数量: {sum(len(v) for v in KNOWLEDGE_POINTS.values())} 个
背诵卡片数量: {len(MEMORY_CARDS)} 张

科目列表: {', '.join(QUESTIONS.keys())}
"""
tk.Label(content, text=stats_text, font=("Microsoft YaHei UI", 12),
         bg="white", justify="left").pack(padx=50, anchor="w")

root.mainloop()
