# 背诵模式功能修复 - 产品需求文档

## Overview
- **Summary**: 修复法考辅助学习助手的背诵模式功能不可用问题
- **Purpose**: 背诵模式是核心功能模块之一，用于帮助用户通过卡片翻转方式记忆法律知识点。当前功能不可用，需要定位并修复问题
- **Target Users**: 法考备考用户

## Goals
- 修复背诵模式页面无法正常显示的问题
- 确保卡片数据能正确加载和展示
- 确保卡片翻转、分类筛选、顺序导航等功能正常工作

## Non-Goals (Out of Scope)
- 不新增功能，仅修复现有问题
- 不修改其他页面功能

## Background & Context
- 应用采用三层架构：data层（数据）、core层（业务逻辑）、ui层（界面）
- 背诵卡片数据存储在 `app/data/memory_cards.py`，共72张卡片，覆盖8个科目
- DataManager 提供统一的数据访问接口 `get_memory_cards()`
- MemoryPage 负责背诵模式的UI展示和交互

## Functional Requirements
- **FR-1**: 背诵模式页面能够正常显示，包含分类筛选和卡片展示区域
- **FR-2**: 卡片数据能够正确加载并展示正面（问题）和背面（答案）
- **FR-3**: 卡片翻转功能正常工作（点击查看答案/隐藏答案）
- **FR-4**: 分类筛选功能正常工作（按科目筛选卡片）
- **FR-5**: 导航功能正常工作（上一张、下一张、打乱顺序）

## Non-Functional Requirements
- **NFR-1**: 页面响应时间 < 1秒
- **NFR-2**: 界面样式与其他页面保持一致

## Constraints
- **Technical**: Python 3.x, Tkinter GUI框架
- **Dependencies**: 不引入新的第三方库

## Assumptions
- 数据层（memory_cards.py）数据完整且格式正确
- DataManager 的 get_memory_cards() 方法工作正常

## Acceptance Criteria

### AC-1: 背诵模式页面正常显示
- **Given**: 用户启动应用并点击"背诵模式"导航按钮
- **When**: 页面切换到背诵模式
- **Then**: 页面显示标题、分类选择器和卡片展示区域
- **Verification**: `human-judgment`

### AC-2: 卡片数据正确加载
- **Given**: 背诵模式页面已显示
- **When**: 选择"全部"分类或特定科目分类
- **Then**: 显示对应科目的背诵卡片，显示科目名称、序号/总数信息
- **Verification**: `programmatic`

### AC-3: 卡片翻转功能正常
- **Given**: 卡片正面（问题）已显示
- **When**: 点击"点击查看答案"按钮
- **Then**: 卡片翻转为背面（答案），按钮文字变为"隐藏答案"
- **Verification**: `human-judgment`

### AC-4: 分类筛选功能正常
- **Given**: 页面已显示所有卡片
- **When**: 选择某个科目分类（如"民法"）
- **Then**: 只显示该科目的卡片，状态栏显示分类名称和卡片数量
- **Verification**: `human-judgment`

### AC-5: 导航功能正常
- **Given**: 卡片已显示
- **When**: 点击"上一张"、"下一张"、"打乱顺序"按钮
- **Then**: 卡片按预期切换，顺序正确
- **Verification**: `human-judgment`

## Open Questions
- [ ] 需要确认具体的错误表现（空白页面、崩溃、功能无响应等）
- [ ] 需要确认是否有异常日志或错误信息