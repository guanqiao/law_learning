# 题库练习页面GUI简化 - 实现计划

## [x] Task 1: 移除题目信息栏中的进度信息
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 修改 `_render_question` 方法，从 `info_frame` 中移除进度信息（`| 进度: X/Y`）
  - 信息栏只保留：科目、章节、题型
- **Acceptance Criteria Addressed**: AC-1, AC-2
- **Test Requirements**:
  - `human-judgment` TR-1.1: 信息栏不再显示进度信息
  - `human-judgment` TR-1.2: 信息栏只显示科目、章节、题型

## [x] Task 2: 移除题目标题中的序号重复显示
- **Priority**: P0
- **Depends On**: Task 1
- **Description**: 
  - 修改 `_render_question` 方法，移除题目标题中的"第 X 题"显示
  - 进度序号统一由进度导航区域展示
- **Acceptance Criteria Addressed**: AC-1
- **Test Requirements**:
  - `human-judgment` TR-2.1: 题目内容上方不再显示"第 X 题"
  - `human-judgment` TR-2.2: 进度信息在进度导航区域清晰可见

## [x] Task 3: 简化进度导航区域
- **Priority**: P1
- **Depends On**: Task 1, Task 2
- **Description**: 
  - 优化 `_render_progress` 方法，使进度展示更简洁
  - 确保进度条和页码按钮布局紧凑清晰
- **Acceptance Criteria Addressed**: AC-3
- **Test Requirements**:
  - `human-judgment` TR-3.1: 进度导航区域布局紧凑
  - `human-judgment` TR-3.2: 页码按钮清晰可点击

## [/] Task 4: 验证功能完整性
- **Priority**: P0
- **Depends On**: Task 1, Task 2, Task 3
- **Description**: 
  - 运行应用程序，测试答题、提交、翻页、收藏等功能
  - 确保UI简化后所有原有功能正常工作
- **Acceptance Criteria Addressed**: AC-4
- **Test Requirements**:
  - `programmatic` TR-4.1: 应用程序能正常启动
  - `programmatic` TR-4.2: 选择科目后能正常加载题目
  - `programmatic` TR-4.3: 答题提交功能正常
  - `programmatic` TR-4.4: 翻页功能正常
  - `programmatic` TR-4.5: 收藏功能正常