# -*- coding: utf-8 -*-
from app.data.questions.minfa import questions as minfa_questions
from app.data.questions.xingfa import questions as xingfa_questions
from app.data.questions.xingzhengfa import questions as xingzhengfa_questions
from app.data.questions.shangfa import questions as shangfa_questions
from app.data.questions.jingjifa import questions as jingjifa_questions
from app.data.questions.xingssusongfa import questions as xingssusongfa_questions
from app.data.questions.minsusongfa import questions as minsusongfa_questions
from app.data.questions.lilunfa import questions as lilunfa_questions
from app.data.questions.guojifa import questions as guojifa_questions
from app.data.questions.zhishichanquanfa import questions as zhishichanquanfa_questions
from app.data.questions.huanjingziyuanfa import questions as huanjingziyuanfa_questions
from app.data.questions.laodongshebaofa import questions as laodongshebaofa_questions
from app.data.questions.sifazhidu import questions as sifazhidu_questions

all_questions = {
    "民法": minfa_questions,
    "刑法": xingfa_questions,
    "行政法": xingzhengfa_questions,
    "商法": shangfa_questions,
    "经济法": jingjifa_questions,
    "刑事诉讼法": xingssusongfa_questions,
    "民事诉讼法": minsusongfa_questions,
    "理论法": lilunfa_questions,
    "国际法": guojifa_questions,
    "知识产权法": zhishichanquanfa_questions,
    "环境资源法": huanjingziyuanfa_questions,
    "劳动与社会保障法": laodongshebaofa_questions,
    "司法制度": sifazhidu_questions
}


def get_questions(subject=None):
    if subject:
        return all_questions.get(subject, [])
    return all_questions


def get_subjects():
    return list(all_questions.keys())
