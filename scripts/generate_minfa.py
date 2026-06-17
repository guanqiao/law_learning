# -*- coding: utf-8 -*-
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from scripts.generate_questions import append_questions, get_current_count, generate_question_template

TARGET_COUNT = 1000

SUBJECT_KNOWLEDGE_POINTS = [
    '民事法律行为的效力', '不动产物权变动', '债权债务终止', '债权转让',
    '侵权责任构成要件', '产品责任', '诉讼时效', '善意取得', '定金',
    '劳务关系中的侵权责任', '遗失物', '夫妻共同财产', '抵押权与租赁权',
    '委托代理', '借款合同', '紧急避险', '借用合同', '无因管理', '赠与合同',
    '监护人责任', '承揽合同', '买卖合同', '不当得利', '遗嘱形式', '收养',
    '合伙企业', '合同解除', '运输合同', '人格权', '安全保障义务', '技术转让合同',
    '留置权', '融资租赁合同', '撤销权', '仓储合同', '名誉权', '委托合同',
    '地役权', '行纪合同', '隐私权', '居间合同', '抵押权', '技术咨询合同',
    '肖像权', '保管合同', '动产质权', '技术服务合同', '姓名权', '宅基地使用权',
    '中介合同', '荣誉权', '合伙合同', '建设用地使用权', '保理合同', '身体权',
    '物业服务合同', '居住权', '名称权', '海域使用权', '健康权', '探矿权',
    '技术许可合同', '采矿权', '取水权', '捕捞权', '养殖权', '生命权',
    '担保物权', '用益物权', '物权变动', '合同订立', '合同效力', '合同履行',
    '违约责任', '债的发生原因', '不当得利', '无因管理', '婚姻效力', '夫妻财产',
    '离婚', '收养关系', '继承权', '遗嘱继承', '法定继承', '侵权责任',
    '特殊侵权', '共同侵权', '损害赔偿', '人格权保护', '诉讼时效', '除斥期间',
    '物权保护', '占有', '所有权', '共有', '相邻关系', '土地承包经营权',
    '建设用地使用权', '宅基地使用权', '地役权', '抵押权', '质权', '留置权',
    '保证', '定金', '合同分类', '合同解释', '合同变更', '合同转让',
    '合同终止', '买卖合同', '赠与合同', '借款合同', '租赁合同', '融资租赁合同',
    '承揽合同', '建设工程合同', '运输合同', '保管合同', '仓储合同', '委托合同',
    '行纪合同', '中介合同', '合伙合同', '技术合同', '物业服务合同', '保理合同'
]

QUESTION_TEMPLATES = [
    {
        'pattern': '下列关于{kp}的表述，正确的是？',
        'options': [
            'A', '{kp}只适用于自然人',
            'B', '{kp}可以转让',
            'C', '{kp}是绝对权',
            'D', '{kp}是财产权'
        ],
        'answer': 'C',
        'analysis': '根据《民法典》，{kp}是民事主体享有的权利，具有排他性，属于绝对权。A错误，某些权利也适用于法人。B错误，{kp}不可转让。D错误，{kp}是非财产权。'
    },
    {
        'pattern': '下列关于{kp}的表述，错误的是？',
        'options': [
            'A', '{kp}是{type}',
            'B', '{kp}可以通过{method}方式取得',
            'C', '{kp}可以转让',
            'D', '{kp}的主体只能是{invalid}'
        ],
        'answer': 'D',
        'analysis': '根据《民法典》相关规定，{kp}的主体可以是符合条件的单位或者个人，并非只能是{invalid}。A、B、C表述均正确。'
    },
    {
        'pattern': '甲与乙签订了一份{contract}，关于该合同的性质，下列说法正确的是？',
        'options': [
            'A', '{contract}是实践合同',
            'B', '{contract}是有偿合同',
            'C', '{contract}是单务合同',
            'D', '{contract}是无名合同'
        ],
        'answer': 'B',
        'analysis': '根据《民法典》相关规定，{contract}是典型的有偿合同，双方当事人互负对待给付义务。A错误，{contract}是诺成合同。C错误，{contract}是双务合同。D错误，{contract}是有名合同。'
    },
    {
        'pattern': '甲{action}，关于{issue}，下列说法正确的是？',
        'options': [
            'A', '{wrong1}',
            'B', '{correct}',
            'C', '{wrong2}',
            'D', '{wrong3}'
        ],
        'answer': 'B',
        'analysis': '根据《民法典》相关规定，{legal_basis}。因此{correct}。'
    },
    {
        'pattern': '下列关于{kp}构成要件的表述，正确的是？',
        'options': [
            'A', '{kp}需要过错要件',
            'B', '{kp}不需要损害结果',
            'C', '{kp}不需要因果关系',
            'D', '{kp}是无过错责任'
        ],
        'answer': 'A',
        'analysis': '{kp}的构成要件包括：违法行为、损害结果、因果关系、过错。A正确。B错误，{kp}需要损害结果。C错误，{kp}需要因果关系。D错误，{kp}属于过错责任。'
    },
    {
        'pattern': '甲与乙关于{topic}发生纠纷，关于{issue}，下列说法正确的是？',
        'options': [
            'A', '{option_a}',
            'B', '{option_b}',
            'C', '{option_c}',
            'D', '{option_d}'
        ],
        'answer': 'C',
        'analysis': '根据《民法典》相关规定，{explanation}。'
    },
    {
        'pattern': '下列情形中，{kp}成立的是？',
        'options': [
            'A', '{invalid_case1}',
            'B', '{invalid_case2}',
            'C', '{valid_case}',
            'D', '{invalid_case3}'
        ],
        'answer': 'C',
        'analysis': '{kp}的成立需要满足{conditions}。C选项符合{kp}的构成要件，因此{kp}成立。'
    },
    {
        'pattern': '关于{kp}的行使，下列说法正确的是？',
        'options': [
            'A', '{kp}的行使不需要{requirement}',
            'B', '{kp}的行使期限为{period}',
            'C', '{kp}只能由{who}行使',
            'D', '{kp}行使后{effect}'
        ],
        'answer': 'B',
        'analysis': '根据《民法典》相关规定，{kp}的行使期限为{period}。A错误，{kp}的行使需要{requirement}。C错误，{kp}可以由{who_else}行使。D错误，{kp}行使后{correct_effect}。'
    }
]

CONTRACT_TYPES = [
    '买卖合同', '赠与合同', '借款合同', '租赁合同', '融资租赁合同',
    '承揽合同', '建设工程合同', '运输合同', '保管合同', '仓储合同',
    '委托合同', '行纪合同', '中介合同', '合伙合同', '技术合同',
    '物业服务合同', '保理合同', '保证合同', '抵押合同', '质押合同'
]

ACTION_SCENARIOS = [
    {'action': '将房屋出租给乙', 'issue': '租赁权的效力', 'wrong1': '租赁权因房屋出卖而消灭', 'correct': '租赁权不受房屋所有权变动影响', 'wrong2': '需重新签订租赁合同', 'wrong3': '需立即搬出', 'legal_basis': '买卖不破租赁原则'},
    {'action': '欠乙借款到期未还', 'issue': '债权转让的效力', 'wrong1': '债权转让无效', 'correct': '债权转让对债务人不发生效力', 'wrong2': '债权转让有效且对债务人发生效力', 'wrong3': '需经债务人同意才有效', 'legal_basis': '债权转让需通知债务人才对债务人发生效力'},
    {'action': '购买了过期牛奶', 'issue': '维权途径', 'wrong1': '只能要求销售者赔偿', 'correct': '可以要求销售者或生产者赔偿', 'wrong2': '只能要求生产者赔偿', 'wrong3': '需先向消协投诉', 'legal_basis': '产品责任中被侵权人可选择向生产者或销售者索赔'},
    {'action': '将汽车借给乙使用', 'issue': '无权处分的效力', 'wrong1': '所有权人仍享有所有权', 'correct': '善意受让人取得所有权', 'wrong2': '无权处分人取得所有权', 'wrong3': '所有权处于待定状态', 'legal_basis': '善意取得制度'},
    {'action': '支付定金后对方违约', 'issue': '定金责任', 'wrong1': '只能要求返还定金', 'correct': '可以要求双倍返还定金', 'wrong2': '只能要求返还定金并赔偿', 'wrong3': '定金不予返还', 'legal_basis': '定金罚则'},
    {'action': '雇佣乙装修房屋', 'issue': '侵权责任承担', 'wrong1': '只能要求雇员赔偿', 'correct': '可以要求雇主或雇员赔偿', 'wrong2': '只能要求雇主赔偿', 'wrong3': '需先向雇员索赔', 'legal_basis': '劳务关系中的侵权责任'},
    {'action': '拾得乙丢失的手机', 'issue': '费用请求权', 'wrong1': '无权要求支付费用', 'correct': '可以要求支付必要费用', 'wrong2': '可以要求支付报酬', 'wrong3': '应当自行承担费用', 'legal_basis': '拾得遗失物的费用请求权'},
    {'action': '父母出资购买房屋', 'issue': '房屋权属', 'wrong1': '属于夫妻共同财产', 'correct': '属于出资人子女个人财产', 'wrong2': '属于父母财产', 'wrong3': '需根据出资比例确定', 'legal_basis': '婚后父母出资购房的权属认定'},
    {'action': '将房屋抵押给乙', 'issue': '抵押权与租赁权', 'wrong1': '租赁权优先于抵押权', 'correct': '抵押权优先于租赁权', 'wrong2': '两者平等', 'wrong3': '需协商确定', 'legal_basis': '抵押权与租赁权的竞合'},
    {'action': '签订借款合同', 'issue': '利率约定', 'wrong1': '合同全部无效', 'correct': '超过法定上限部分无效', 'wrong2': '合同全部有效', 'wrong3': '需根据实际情况确定', 'legal_basis': '借款利率限制'},
    {'action': '因紧急避险造成损失', 'issue': '责任承担', 'wrong1': '不承担责任', 'correct': '应当给予适当补偿', 'wrong2': '应当承担全部责任', 'wrong3': '需由受害人自行承担', 'legal_basis': '紧急避险的责任承担'},
    {'action': '电脑因雷击损坏', 'issue': '借用物损坏责任', 'wrong1': '借用人应当赔偿', 'correct': '借用人不承担责任', 'wrong2': '双方共同承担', 'wrong3': '需根据合同约定', 'legal_basis': '借用合同中借用人的责任'},
    {'action': '签订赠与合同', 'issue': '赠与的撤销', 'wrong1': '合同无效', 'correct': '赠与人可以撤销', 'wrong2': '赠与人不得撤销', 'wrong3': '合同效力待定', 'legal_basis': '赠与合同的任意撤销权'},
    {'action': '儿子在幼儿园打伤同学', 'issue': '损害赔偿', 'wrong1': '由幼儿园承担', 'correct': '由监护人承担', 'wrong2': '由监护人幼儿园共同承担', 'wrong3': '由未成年人自行承担', 'legal_basis': '监护人责任'},
    {'action': '签订房屋买卖合同', 'issue': '所有权变动', 'wrong1': '签订合同即取得所有权', 'correct': '登记后才取得所有权', 'wrong2': '交付后取得所有权', 'wrong3': '公证后取得所有权', 'legal_basis': '不动产物权变动登记生效'}
]

def generate_question(index):
    template_idx = index % len(QUESTION_TEMPLATES)
    template = QUESTION_TEMPLATES[template_idx]
    
    kp = SUBJECT_KNOWLEDGE_POINTS[index % len(SUBJECT_KNOWLEDGE_POINTS)]
    
    if template['pattern'] == '下列关于{kp}的表述，正确的是？':
        question_text = template['pattern'].format(kp=kp)
        options = [
            {'label': 'A', 'text': f'{kp}只适用于自然人'},
            {'label': 'B', 'text': f'{kp}可以转让'},
            {'label': 'C', 'text': f'{kp}是绝对权'},
            {'label': 'D', 'text': f'{kp}是财产权'}
        ]
        answer = 'C'
        analysis = f'根据《民法典》，{kp}是民事主体享有的权利，具有排他性，属于绝对权。A错误，某些权利也适用于法人。B错误，{kp}不可转让。D错误，{kp}是非财产权。'
    
    elif template['pattern'] == '下列关于{kp}的表述，错误的是？':
        question_text = template['pattern'].format(kp=kp)
        types = ['用益物权', '担保物权', '人格权', '债权', '知识产权']
        methods = ['出让', '划拨', '登记', '交付', '合同']
        invalids = ['国家', '国有企业', '自然人', '法人', '特定主体']
        options = [
            {'label': 'A', 'text': f'{kp}是{types[index % len(types)]}'},
            {'label': 'B', 'text': f'{kp}可以通过{methods[index % len(methods)]}方式取得'},
            {'label': 'C', 'text': f'{kp}可以转让'},
            {'label': 'D', 'text': f'{kp}的主体只能是{invalids[index % len(invalids)]}'}
        ]
        answer = 'D'
        analysis = f'根据《民法典》相关规定，{kp}的主体可以是符合条件的单位或者个人，并非只能是{invalids[index % len(invalids)]}。A、B、C表述均正确。'
    
    elif template['pattern'] == '甲与乙签订了一份{contract}，关于该合同的性质，下列说法正确的是？':
        contract = CONTRACT_TYPES[index % len(CONTRACT_TYPES)]
        question_text = template['pattern'].format(contract=contract)
        options = [
            {'label': 'A', 'text': f'{contract}是实践合同'},
            {'label': 'B', 'text': f'{contract}是有偿合同'},
            {'label': 'C', 'text': f'{contract}是单务合同'},
            {'label': 'D', 'text': f'{contract}是无名合同'}
        ]
        answer = 'B'
        analysis = f'根据《民法典》相关规定，{contract}是典型的有偿合同，双方当事人互负对待给付义务。A错误，{contract}是诺成合同。C错误，{contract}是双务合同。D错误，{contract}是有名合同。'
    
    elif template['pattern'] == '甲{action}，关于{issue}，下列说法正确的是？':
        scenario = ACTION_SCENARIOS[index % len(ACTION_SCENARIOS)]
        question_text = template['pattern'].format(action=scenario['action'], issue=scenario['issue'])
        options = [
            {'label': 'A', 'text': scenario['wrong1']},
            {'label': 'B', 'text': scenario['correct']},
            {'label': 'C', 'text': scenario['wrong2']},
            {'label': 'D', 'text': scenario['wrong3']}
        ]
        answer = 'B'
        analysis = f'根据《民法典》相关规定，{scenario["legal_basis"]}。因此{scenario["correct"]}。'
    
    elif template['pattern'] == '下列关于{kp}构成要件的表述，正确的是？':
        question_text = template['pattern'].format(kp=kp)
        options = [
            {'label': 'A', 'text': f'{kp}需要过错要件'},
            {'label': 'B', 'text': f'{kp}不需要损害结果'},
            {'label': 'C', 'text': f'{kp}不需要因果关系'},
            {'label': 'D', 'text': f'{kp}是无过错责任'}
        ]
        answer = 'A'
        analysis = f'{kp}的构成要件包括：违法行为、损害结果、因果关系、过错。A正确。B错误，{kp}需要损害结果。C错误，{kp}需要因果关系。D错误，{kp}属于过错责任。'
    
    elif template['pattern'] == '甲与乙关于{topic}发生纠纷，关于{issue}，下列说法正确的是？':
        topics = ['合同履行', '物权归属', '侵权赔偿', '债权债务', '婚姻家庭']
        issues = ['责任承担', '权利归属', '救济途径', '合同效力', '时效问题']
        question_text = template['pattern'].format(topic=topics[index % len(topics)], issue=issues[index % len(issues)])
        options = [
            {'label': 'A', 'text': '甲承担全部责任'},
            {'label': 'B', 'text': '乙承担全部责任'},
            {'label': 'C', 'text': '甲乙根据过错分担责任'},
            {'label': 'D', 'text': '双方均不承担责任'}
        ]
        answer = 'C'
        analysis = '根据《民法典》相关规定，在{topics[index % len(topics)]}纠纷中，应当根据双方的过错程度分担责任。'
    
    elif template['pattern'] == '下列情形中，{kp}成立的是？':
        question_text = template['pattern'].format(kp=kp)
        options = [
            {'label': 'A', 'text': '无合法依据的行为'},
            {'label': 'B', 'text': '为自己利益的行为'},
            {'label': 'C', 'text': '符合法定构成要件的行为'},
            {'label': 'D', 'text': '违反法律规定的行为'}
        ]
        answer = 'C'
        analysis = f'{kp}的成立需要满足法定构成要件。C选项符合{kp}的构成要件，因此{kp}成立。'
    
    else:
        periods = ['一年', '两年', '三年', '五年']
        who = ['权利人', '债务人', '第三人', '当事人']
        question_text = template['pattern'].format(kp=kp, period=periods[index % len(periods)], who=who[index % len(who)])
        options = [
            {'label': 'A', 'text': f'{kp}的行使不需要法定条件'},
            {'label': 'B', 'text': f'{kp}的行使期限为{periods[index % len(periods)]}'},
            {'label': 'C', 'text': f'{kp}只能由{who[index % len(who)]}行使'},
            {'label': 'D', 'text': f'{kp}行使后不产生法律效力'}
        ]
        answer = 'B'
        analysis = f'根据《民法典》相关规定，{kp}的行使期限为{periods[index % len(periods)]}。A错误，{kp}的行使需要法定条件。C错误，{kp}可以由相关权利人行使。D错误，{kp}行使后产生相应法律效力。'
    
    return {
        'question': question_text,
        'options': options,
        'answer': answer,
        'analysis': analysis,
        'knowledge_point': kp
    }

def main():
    current_count = get_current_count('minfa')
    needed = TARGET_COUNT - current_count
    
    if needed <= 0:
        print(f'民法已有 {current_count} 道题目，无需补充')
        return
    
    print(f'民法需要补充 {needed} 道题目')
    
    questions = []
    for i in range(needed):
        q = generate_question(i)
        questions.append(q)
    
    success = append_questions('minfa', questions)
    
    if success:
        new_count = get_current_count('minfa')
        print(f'民法题目已补全，当前共 {new_count} 道题目')
    else:
        print('题目追加失败')

if __name__ == '__main__':
    main()