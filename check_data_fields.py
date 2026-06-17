# -*- coding: utf-8 -*-
import sys
sys.path.insert(0, '.')
from app.data import QUESTIONS

for subject, questions in QUESTIONS.items():
    if questions:
        q = questions[0]
        keys = list(q.keys())
        print(f'{subject}: {keys}')
        print(f'  analysis: {"analysis" in keys}')
        print(f'  explanation: {"explanation" in keys}')
        if 'analysis' in q:
            print(f'  analysis value: {q["analysis"][:50]}...')
        if 'explanation' in q:
            print(f'  explanation value: {q["explanation"][:50]}...')
        break
