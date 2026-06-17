#!/usr/bin/env python
# -*- coding: utf-8 -*-
print("Hello World")
import tkinter as tk
root = tk.Tk()
root.title("Test")
label = tk.Label(root, text="Hello Tkinter")
label.pack()
root.mainloop()