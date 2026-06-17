# 背诵卡片全面扩展 - 产品需求文档

## Overview
- **Summary**: 将法考学习应用中的背诵卡片从8个科目74张扩展到13个科目112张，覆盖所有知识点。
- **Purpose**: 确保用户在使用记忆模式学习时，能够覆盖全部13个科目、112个知识点，提升学习完整性和备考效果。
- **Target Users**: 法考备考学员

## Goals
- [ ] 将背诵卡片从74张扩展到112张
- [ ] 科目从8个扩展到13个，与知识点完全对应
- [ ] 每个知识点都有对应的背诵卡片

## Non-Goals (Out of Scope)
- 不修改知识点数据结构
- 不调整背诵卡片的展示UI
- 不修改题目数据

## Background & Context
- 当前应用知识点包含13个科目，共112个知识点
- 当前背诵卡片只有8个科目，74张卡片
- 需要扩展5个新科目并拆分部分现有科目

## Functional Requirements
- **FR-1**: 新增商法科目，包含10张背诵卡片
- **FR-2**: 新增经济法科目，包含8张背诵卡片
- **FR-3**: 新增知识产权法科目，包含8张背诵卡片
- **FR-4**: 新增劳动与社会保障法科目，包含8张背诵卡片
- **FR-5**: 新增环境资源法科目，包含8张背诵卡片
- **FR-6**: 新增司法制度科目，包含8张背诵卡片
- **FR-7**: 新增国际法科目，包含8张背诵卡片
- **FR-8**: 拆分现有商经法科目为商法、经济法、知识产权法、劳动法
- **FR-9**: 拆分现有三国法科目为国际法
- **FR-10**: 调整理论法科目从11张调整为9张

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

### AC-1: 总卡片数达到112张
- **Given**: 当前卡片74张，知识点112个
- **When**: 完成所有扩展后
- **Then**: 总卡片数为112张
- **Verification**: `programmatic`

### AC-2: 科目数量达到13个
- **Given**: 当前8个科目，知识点13个科目
- **When**: 完成所有扩展后
- **Then**: 卡片科目数量为13个，与知识点一致
- **Verification**: `programmatic`

### AC-3: 每科卡片数与知识点数一致
- **Given**: 每科知识点数量确定
- **When**: 完成扩展后
- **Then**: 每科卡片数等于知识点数
- **Verification**: `programmatic`

### AC-4: 卡片格式符合规范
- **Given**: 现有卡片格式为{"front": "...", "back": "...", "category": "...", "tags": [...]}
- **When**: 新增卡片后
- **Then**: 所有卡片格式与现有卡片一致
- **Verification**: `programmatic`

### AC-5: 测试无回归问题
- **Given**: 现有测试套件
- **When**: 运行测试后
- **Then**: 所有测试通过
- **Verification**: `programmatic`

## Open Questions
- [x] 无
