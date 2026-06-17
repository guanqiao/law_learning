# -*- coding: utf-8 -*-
import os
import sys
import ast
import argparse
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

QUESTIONS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'app', 'data', 'questions')

SUBJECTS = {
    'minfa': '民法',
    'xingfa': '刑法',
    'xingzhengfa': '行政法',
    'shangfa': '商法',
    'jingjifa': '经济法',
    'xingssusongfa': '刑事诉讼法',
    'minsusongfa': '民事诉讼法',
    'lilunfa': '理论法',
    'guojifa': '国际法',
    'zhishichanquanfa': '知识产权法',
    'huanjingziyuanfa': '环境资源法',
    'laodongshebaofa': '劳动与社会保障法',
    'sifazhidu': '司法制度'
}


def read_questions(subject_code):
    """读取现有题目文件"""
    file_path = os.path.join(QUESTIONS_DIR, f'{subject_code}.py')
    if not os.path.exists(file_path):
        return []
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    module = ast.parse(content)
    for node in module.body:
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name) and target.id == 'questions':
                    return ast.literal_eval(node.value)
    
    return []


def get_current_count(subject_code):
    """获取当前题目数量"""
    questions = read_questions(subject_code)
    return len(questions)


def validate_question(question):
    """验证题目格式是否正确"""
    required_fields = ['question', 'options', 'answer', 'analysis', 'knowledge_point']
    for field in required_fields:
        if field not in question:
            return False, f'缺少字段: {field}'
    
    if not isinstance(question['options'], list) or len(question['options']) != 4:
        return False, '选项数量必须为4个'
    
    for opt in question['options']:
        if 'label' not in opt or 'text' not in opt:
            return False, '选项缺少label或text字段'
        if opt['label'] not in ['A', 'B', 'C', 'D']:
            return False, f'选项标签无效: {opt["label"]}'
    
    if question['answer'] not in ['A', 'B', 'C', 'D']:
        return False, f'答案无效: {question["answer"]}'
    
    return True, '验证通过'


def append_questions(subject_code, new_questions):
    """将新题目追加到现有文件"""
    file_path = os.path.join(QUESTIONS_DIR, f'{subject_code}.py')
    
    for q in new_questions:
        valid, msg = validate_question(q)
        if not valid:
            print(f'题目验证失败: {msg}')
            return False
    
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    lines = content.split('\n')
    last_non_empty = len(lines) - 1
    while last_non_empty >= 0 and lines[last_non_empty].strip() == '':
        last_non_empty -= 1
    
    if last_non_empty < 0 or not lines[last_non_empty].strip().endswith(']'):
        print(f'文件格式错误，无法追加: {file_path}')
        return False
    
    lines[last_non_empty] = lines[last_non_empty].rstrip()[:-1]
    
    prev_line = last_non_empty - 1
    while prev_line >= 0 and lines[prev_line].strip() == '':
        prev_line -= 1
    
    if prev_line >= 0 and lines[prev_line].strip().endswith('}'):
        lines[prev_line] = lines[prev_line].rstrip() + ','
    
    for i, q in enumerate(new_questions):
        question_json = json.dumps(q, ensure_ascii=False)
        if i > 0:
            lines.insert(last_non_empty + i, ',' + '    ' + question_json)
        else:
            lines.insert(last_non_empty + i, '    ' + question_json)
    
    lines[last_non_empty + len(new_questions)] = ']'
    
    new_content = '\n'.join(lines)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    
    print(f'成功追加 {len(new_questions)} 道题目到 {subject_code}.py')
    return True


def generate_question_template(question_text, options, answer, analysis, knowledge_point):
    """生成题目模板"""
    return {
        "question": question_text,
        "options": [
            {"label": "A", "text": options[0]},
            {"label": "B", "text": options[1]},
            {"label": "C", "text": options[2]},
            {"label": "D", "text": options[3]}
        ],
        "answer": answer,
        "analysis": analysis,
        "knowledge_point": knowledge_point
    }


def generate_batch_questions(subject_code, count, question_generator):
    """批量生成题目"""
    current_count = get_current_count(subject_code)
    needed = count - current_count
    
    if needed <= 0:
        print(f'{SUBJECTS[subject_code]}已有 {current_count} 道题目，无需补充')
        return []
    
    print(f'{SUBJECTS[subject_code]}需要补充 {needed} 道题目')
    
    questions = []
    for i in range(needed):
        q = question_generator(i + current_count)
        questions.append(q)
    
    return questions


def verify_all_files():
    """验证所有科目文件"""
    results = []
    for code, name in SUBJECTS.items():
        count = get_current_count(code)
        file_path = os.path.join(QUESTIONS_DIR, f'{code}.py')
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            ast.parse(content)
            syntax_ok = True
        except SyntaxError as e:
            syntax_ok = False
            error_msg = str(e)
        
        questions = read_questions(code)
        valid_count = 0
        invalid_details = []
        
        for i, q in enumerate(questions):
            valid, msg = validate_question(q)
            if valid:
                valid_count += 1
            else:
                invalid_details.append(f'第{i+1}题: {msg}')
        
        results.append({
            'subject': name,
            'code': code,
            'total': count,
            'valid': valid_count,
            'invalid': count - valid_count,
            'syntax_ok': syntax_ok,
            'invalid_details': invalid_details[:5]
        })
    
    return results


def print_verification_results(results):
    """打印验证结果"""
    print('=' * 80)
    print('法考真题数据验证报告')
    print('=' * 80)
    
    for r in results:
        print(f'\n{r["subject"]} ({r["code"]}):')
        print(f'  总题数: {r["total"]}')
        print(f'  有效题目: {r["valid"]}')
        print(f'  无效题目: {r["invalid"]}')
        print(f'  语法检查: {"通过" if r["syntax_ok"] else "失败"}')
        
        if r['invalid_details']:
            print('  无效题目详情:')
            for detail in r['invalid_details']:
                print(f'    - {detail}')
    
    print('\n' + '=' * 80)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='法考真题生成与管理工具')
    parser.add_argument('--verify', action='store_true', help='验证所有科目数据')
    parser.add_argument('--count', action='store_true', help='显示各科目题目数量')
    parser.add_argument('--subject', type=str, help='指定科目代码')
    parser.add_argument('--target', type=int, default=1000, help='目标题量（默认1000）')
    
    args = parser.parse_args()
    
    if args.verify:
        results = verify_all_files()
        print_verification_results(results)
    elif args.count:
        print('各科目题目数量:')
        for code, name in SUBJECTS.items():
            count = get_current_count(code)
            print(f'  {name}: {count} 题')
    elif args.subject:
        if args.subject not in SUBJECTS:
            print(f'无效科目代码: {args.subject}')
            print(f'可用科目: {", ".join(SUBJECTS.keys())}')
        else:
            count = get_current_count(args.subject)
            print(f'{SUBJECTS[args.subject]}当前有 {count} 道题目')
            print(f'目标题量: {args.target}')
            print(f'还需补充: {max(0, args.target - count)} 道题目')
    else:
        parser.print_help()