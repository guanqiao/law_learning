# 题库练习页面GUI简化 - 产品需求文档

## Overview
- **Summary**: 简化题库练习页面的UI布局，消除左右重复显示的内容，优化信息展示层次，提升用户体验。
- **Purpose**: 解决当前练习页面中进度信息重复显示、布局层级复杂的问题，使界面更简洁清晰。
- **Target Users**: 法考学习助手的用户

## Goals
- 消除进度信息在多个位置的重复显示
- 简化页面布局结构，减少嵌套层级
- 优化题目展示区域，使信息层次更清晰
- 保持原有功能不变，仅优化UI表现

## Non-Goals (Out of Scope)
- 不修改答题逻辑和数据流程
- 不改变其他页面（错题本、模拟考试等）
- 不改变整体配色方案

## Background & Context
当前 `practice_page.py` 存在以下UI问题：
- 进度信息在三处重复显示：进度条Canvas、题目信息栏(info_frame)、题目标题
- 页面使用嵌套滚动容器，布局层级复杂
- 信息展示分散，用户需要在多个区域查看相同内容

## Functional Requirements
- **FR-1**: 移除重复的进度信息显示，只保留一处清晰展示
- **FR-2**: 简化题目信息栏，移除冗余内容
- **FR-3**: 优化布局结构，减少嵌套滚动容器
- **FR-4**: 保持原有功能完整性（答题、收藏、翻页等）

## Non-Functional Requirements
- **NFR-1**: UI简化后不影响原有功能的使用
- **NFR-2**: 界面响应速度保持不变
- **NFR-3**: 适配不同窗口尺寸

## Constraints
- **Technical**: 基于现有tkinter框架，不引入新依赖
- **Dependencies**: 依赖 `base_page.py` 和 `theme.py`

## Assumptions
- 用户希望保持单题显示模式
- 进度导航功能需要保留（题号跳转）
- 收藏功能需要保留

## Acceptance Criteria

### AC-1: 进度信息去重
- **Given**: 用户进入题库练习页面
- **When**: 查看题目界面
- **Then**: 进度信息只在一个位置显示，不再重复出现
- **Verification**: `human-judgment`

### AC-2: 题目信息栏简化
- **Given**: 用户进入题库练习页面
- **When**: 查看题目信息栏
- **Then**: 信息栏只显示必要信息（科目、章节、题型），不包含进度信息
- **Verification**: `human-judgment`

### AC-3: 布局结构简化
- **Given**: 用户进入题库练习页面
- **When**: 滚动页面查看内容
- **Then**: 页面只有一层滚动区域，布局清晰
- **Verification**: `human-judgment`

### AC-4: 功能完整性
- **Given**: 用户在简化后的页面进行练习
- **When**: 执行答题、收藏、翻页等操作
- **Then**: 所有功能正常工作
- **Verification**: `programmatic`

## Open Questions
- [ ] 暂无