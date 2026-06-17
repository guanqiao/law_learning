# 背诵卡片补全 - 产品需求文档

## Overview
- **Summary**: 补全法考学习应用中理论法科目的背诵卡片，使每个科目的背诵卡片数量与知识点数量匹配。
- **Purpose**: 确保用户在使用记忆模式学习时，能够覆盖所有重要的理论法知识点，提升学习完整性和备考效果。
- **Target Users**: 法考备考学员

## Goals
- [x] 理论法背诵卡片从9张增加到11张，与知识点数量一致
- [x] 补充"司法制度与法律职业"相关背诵卡片
- [x] 补充"习近平法治思想核心要义"相关背诵卡片

## Non-Goals (Out of Scope)
- 不修改其他科目（民法、刑法、行政法、民诉法、刑诉法、三国法、商经法）的背诵卡片
- 不修改知识点数据结构
- 不调整背诵卡片的展示UI

## Background & Context
- 当前应用包含8大科目，每科设计9张背诵卡片，总计72张
- 知识点数据（knowledge_points.py）中理论法包含11个知识点，多于背诵卡片数量
- 其他7个科目知识点与背诵卡片数量一致（均为9个）
- 需要补全理论法缺失的2张背诵卡片

## Functional Requirements
- **FR-1**: 新增"司法制度与法律职业"背诵卡片，包含我国主要司法制度、法律职业群体等核心内容
- **FR-2**: 新增"习近平法治思想核心要义"背诵卡片，包含"十一个坚持"等核心内容

## Non-Functional Requirements
- **NFR-1**: 新增卡片格式与现有卡片一致（包含front、back、category、tags字段）
- **NFR-2**: 内容准确、完整，符合法考大纲要求
- **NFR-3**: 不影响现有应用功能和测试

## Constraints
- **Technical**: Python 3.x，需保持与现有数据结构兼容
- **Dependencies**: 仅修改memory_cards.py文件

## Assumptions
- 现有卡片数据结构和格式不需要变更
- 新增卡片内容应基于knowledge_points.py中的知识点内容

## Acceptance Criteria

### AC-1: 理论法背诵卡片数量补全
- **Given**: 当前理论法背诵卡片9张，知识点11个
- **When**: 补充2张新卡片后
- **Then**: 理论法背诵卡片数量变为11张，与知识点数量一致
- **Verification**: `programmatic`

### AC-2: 新增"司法制度与法律职业"卡片内容完整
- **Given**: 知识点"司法制度与法律职业"包含审判制度、检察制度、律师制度等内容
- **When**: 新增对应背诵卡片
- **Then**: 卡片正面提问涵盖核心内容，背面回答包含关键要点
- **Verification**: `human-judgment`

### AC-3: 新增"习近平法治思想核心要义"卡片内容完整
- **Given**: 知识点"习近平法治思想核心要义"包含"十一个坚持"等内容
- **When**: 新增对应背诵卡片
- **Then**: 卡片正面提问涵盖核心内容，背面回答包含"十一个坚持"要点
- **Verification**: `human-judgment`

### AC-4: 卡片格式符合规范
- **Given**: 现有卡片格式为{"front": "...", "back": "...", "category": "...", "tags": [...]}
- **When**: 新增卡片后
- **Then**: 新增卡片格式与现有卡片一致
- **Verification**: `programmatic`

## Open Questions
- [x] 无
