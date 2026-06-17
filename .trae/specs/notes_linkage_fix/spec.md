# 知识点笔记科目与数据联动修复 - 产品需求文档

## Overview
- **Summary**: 修复知识点笔记页面中科目列表与知识点数据之间的名称不匹配问题，确保选择科目后能正确显示对应的知识点列表和详情内容。
- **Purpose**: 解决用户反馈的"科目和要点还有详情没有联动"问题，让知识点笔记页面的三栏布局（科目列表-知识点列表-知识点详情）能够正常联动工作。
- **Target Users**: 使用知识点笔记功能的法考学习用户。

## Goals
- 修复科目名称与数据不匹配问题，使三栏布局正常联动
- 选择左侧科目时，中间栏正确显示该科目下的知识点列表
- 选择知识点时，右侧栏正确显示该知识点的详情和要点
- 保持现有界面风格和用户体验

## Non-Goals (Out of Scope)
- 不修改知识点数据结构本身
- 不新增功能或页面
- 不修改其他页面的功能

## Background & Context
- 当前 `notes_page.py` 中硬编码了 SUBJECTS 列表，包含13个科目名称
- 实际 `knowledge_points.py` 数据中只有8个科目：民法、刑法、行政法、民诉法、刑诉法、理论法、三国法、商经法
- 科目名称不匹配导致选择科目时返回空的知识点列表，三栏无法联动

## Functional Requirements
- **FR-1**: 科目列表应动态从数据中获取，而非硬编码
- **FR-2**: 选择科目后，知识点列表应正确显示该科目下的所有知识点
- **FR-3**: 选择知识点后，右侧详情栏应正确显示知识点的标题、内容、要点和关联法条

## Non-Functional Requirements
- **NFR-1**: 修复后页面加载时间不应显著增加
- **NFR-2**: 保持与现有界面风格一致

## Constraints
- **Technical**: 需要修改 `notes_page.py`，使其从 `data_manager` 动态获取科目列表
- **Dependencies**: 依赖 `DataManager.get_subjects()` 和 `DataManager.get_knowledge_points()` 方法

## Assumptions
- `DataManager.get_subjects()` 返回的科目列表与 `knowledge_points.py` 中的科目名称一致
- 用户希望看到所有已定义的知识点科目

## Acceptance Criteria

### AC-1: 科目列表动态获取
- **Given**: 应用启动并进入知识点笔记页面
- **When**: 页面加载完成
- **Then**: 左侧科目列表显示所有数据源中的科目（民法、刑法、行政法、民诉法、刑诉法、理论法、三国法、商经法）
- **Verification**: `human-judgment`

### AC-2: 科目选择联动知识点列表
- **Given**: 用户在左侧科目列表中选择"民法"科目
- **When**: 点击科目按钮
- **Then**: 中间知识点列表显示民法下的所有知识点
- **Verification**: `programmatic`

### AC-3: 知识点选择联动详情
- **Given**: 用户在中间知识点列表中选择一个知识点
- **When**: 点击知识点条目
- **Then**: 右侧详情栏显示该知识点的标题、内容、要点和关联法条
- **Verification**: `human-judgment`

### AC-4: 搜索功能正常联动
- **Given**: 用户在搜索框输入关键词
- **When**: 执行搜索
- **Then**: 科目列表高亮匹配科目，知识点列表显示匹配结果
- **Verification**: `human-judgment`

## Open Questions
- [ ] 是否需要对名称不一致的科目（如商法/商经法）进行映射处理？
- [ ] 是否需要在数据中补充缺失的科目（如知识产权法、环境资源法等）？