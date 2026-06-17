# 知识点与考点结合扩展 - 产品需求文档

## Overview
- **Summary**: 将知识点数据与题目中的考点（knowledge_point字段）进行关联整合，扩展知识点内容，使其包含更多考点信息和考试重点，提升学习的针对性和有效性。
- **Purpose**: 解决当前知识点与考点脱节的问题，让学习者能够明确每个知识点对应的考试重点和高频考点，提高备考效率。
- **Target Users**: 法考备考者、法律专业学生、法律从业者

## Goals
- 每个知识点增加`exam_points`字段，列出相关的高频考点
- 每个知识点增加`related_topics`字段，关联相关的知识点名称
- 确保知识点名称与题目中的knowledge_point字段能够匹配
- 扩展知识点的content和key_points内容，使其更贴近考试需求

## Non-Goals (Out of Scope)
- 不修改题目数据结构
- 不改变现有的科目划分
- 不创建新的科目

## Background & Context
- 当前`knowledge_points.py`中每个科目有8-10个知识点，结构为`title`、`content`、`key_points`、`related_law`
- `generate_all_subjects.py`中每个科目有30-50个知识点/考点名称，用于生成题目
- 题目数据中的`knowledge_point`字段引用这些考点名称
- 需要建立知识点与考点之间的映射关系

## Functional Requirements
- **FR-1**: 为每个知识点增加`exam_points`字段，包含3-5个相关高频考点
- **FR-2**: 为每个知识点增加`related_topics`字段，包含2-3个相关知识点名称
- **FR-3**: 更新知识点名称，确保与题目中的knowledge_point字段能够匹配
- **FR-4**: 扩展知识点的content和key_points，增加考试重点内容

## Non-Functional Requirements
- **NFR-1**: 数据结构保持向后兼容，不影响现有功能
- **NFR-2**: 知识点内容准确，符合最新法律法规和司法解释
- **NFR-3**: 考点信息具有代表性，覆盖考试高频内容

## Constraints
- **Technical**: Python数据文件，需保持JSON兼容的字典结构
- **Dependencies**: 依赖`generate_all_subjects.py`中的知识点名称和题目数据

## Assumptions
- 题目中的knowledge_point字段与`generate_all_subjects.py`中的知识点名称一致
- 知识点与考点存在多对多关系，一个知识点可能包含多个考点

## Acceptance Criteria

### AC-1: 知识点增加exam_points字段
- **Given**: 知识点数据已存在
- **When**: 查看知识点数据结构
- **Then**: 每个知识点包含`exam_points`字段，包含3-5个高频考点
- **Verification**: `programmatic`

### AC-2: 知识点增加related_topics字段
- **Given**: 知识点数据已存在
- **When**: 查看知识点数据结构
- **Then**: 每个知识点包含`related_topics`字段，包含2-3个相关知识点名称
- **Verification**: `programmatic`

### AC-3: 知识点名称与考点名称匹配
- **Given**: 题目数据中的knowledge_point字段
- **When**: 验证知识点名称
- **Then**: 知识点名称能够覆盖主要考点名称，匹配率≥80%
- **Verification**: `programmatic`

### AC-4: 知识点内容扩展
- **Given**: 原始知识点内容
- **When**: 对比扩展后的知识点
- **Then**: content和key_points内容更加详细，包含更多考试重点
- **Verification**: `human-judgment`

## Open Questions
- [ ] 是否需要为每个考点单独创建知识点条目？（当前是一个知识点包含多个考点的模式）
