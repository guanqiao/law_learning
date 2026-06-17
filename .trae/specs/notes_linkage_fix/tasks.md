# 知识点笔记科目与数据联动修复 - 实现计划

## [ ] Task 1: 修改 notes_page.py 动态获取科目列表
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 删除 `notes_page.py` 中硬编码的 `SUBJECTS` 列表
  - 修改 `_build_left_panel` 方法，从 `data_manager` 动态获取科目列表
  - 修改 `_refresh_by_keyword` 方法中使用 SUBJECTS 的逻辑，改为使用动态获取的科目列表
- **Acceptance Criteria Addressed**: AC-1
- **Test Requirements**:
  - `programmatic` TR-1.1: 验证 `_build_left_panel` 方法调用 `data_manager.get_subjects()` 获取科目列表
  - `human-judgment` TR-1.2: 页面加载后左侧科目列表显示8个科目（民法、刑法、行政法、民诉法、刑诉法、理论法、三国法、商经法）
- **Notes**: 需要确保 data_manager 在页面初始化时已正确注入

## [ ] Task 2: 修改 _select_subject 方法支持动态科目
- **Priority**: P0
- **Depends On**: Task 1
- **Description**: 
  - 修改 `_select_subject` 方法，移除对硬编码 SUBJECTS 的依赖
  - 修改 `_refresh_kp_list` 方法，确保正确调用 `data_manager.get_knowledge_points()` 获取知识点
- **Acceptance Criteria Addressed**: AC-2
- **Test Requirements**:
  - `programmatic` TR-2.1: 验证选择科目后 `_refresh_kp_list` 调用 `data_manager.get_knowledge_points(subject)` 返回非空列表
  - `human-judgment` TR-2.2: 选择任一科目后，中间知识点列表显示该科目下的知识点数量和标题列表
- **Notes**: 需要验证科目名称与数据中的科目名称完全匹配

## [ ] Task 3: 验证知识点详情联动
- **Priority**: P0
- **Depends On**: Task 2
- **Description**: 
  - 验证 `_on_kp_selected` 和 `_load_kp` 方法正确联动，选择知识点后右侧详情栏显示内容
  - 确保笔记保存功能正常工作
- **Acceptance Criteria Addressed**: AC-3
- **Test Requirements**:
  - `human-judgment` TR-3.1: 选择知识点后，右侧显示标题、关联法条、内容详情、要点列表
  - `human-judgment` TR-3.2: 笔记编辑和保存功能正常
- **Notes**: 此任务主要是验证现有代码逻辑是否正常工作

## [ ] Task 4: 验证搜索功能联动
- **Priority**: P1
- **Depends On**: Task 1
- **Description**: 
  - 验证搜索功能在动态科目列表下正常工作
  - 确保搜索结果正确高亮匹配科目并显示匹配知识点
- **Acceptance Criteria Addressed**: AC-4
- **Test Requirements**:
  - `human-judgment` TR-4.1: 输入关键词后，匹配的科目高亮显示
  - `human-judgment` TR-4.2: 知识点列表显示匹配的知识点结果
- **Notes**: 需要检查 `_refresh_by_keyword` 方法中对 `SUBJECTS` 的引用是否已更新