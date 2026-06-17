# 法考学习助手 - UI测试框架实施计划

## [x] Task 1: 配置UI测试框架（pytest-tkinter）
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 安装pytest-tkinter和pytest-xvfb（用于无图形界面测试）
  - 更新pytest.ini配置UI测试路径
  - 创建测试fixture（虚拟显示、root窗口、mock服务）
- **Acceptance Criteria Addressed**: AC-1
- **Test Requirements**:
  - `programmatic` TR-1.1: pytest能识别并运行tkinter测试
  - `programmatic` TR-1.2: 虚拟显示配置正常，无需实际屏幕
- **Notes**: Windows环境下可能需要不同的无图形方案

## [x] Task 2: 编写BasePage基类单元测试
- **Priority**: P0
- **Depends On**: Task 1
- **Description**: 
  - 测试页面显示/隐藏功能
  - 测试页面刷新功能
  - 测试页面销毁功能
  - 测试便捷方法（create_title、create_button、set_status等）
- **Acceptance Criteria Addressed**: AC-2
- **Test Requirements**:
  - `programmatic` TR-2.1: show()后frame可见
  - `programmatic` TR-2.2: hide()后frame不可见
  - `programmatic` TR-2.3: create_button创建正确样式按钮
- **Notes**: 使用mock的回调函数

## [x] Task 3: 编写MainFrame主框架测试
- **Priority**: P0
- **Depends On**: Task 1
- **Description**: 
  - 测试导航按钮创建和点击
  - 测试页面注册和切换
  - 测试状态栏更新
  - 测试导航高亮切换
- **Acceptance Criteria Addressed**: AC-3
- **Test Requirements**:
  - `programmatic` TR-3.1: 导航按钮正确创建并绑定事件
  - `programmatic` TR-3.2: 页面切换后current_page正确更新
  - `programmatic` TR-3.3: set_status()正确更新状态栏文本
- **Notes**: 使用mock的页面实例和服务

## [x] Task 4: 编写PracticePage题库练习页面测试
- **Priority**: P1
- **Depends On**: Task 1
- **Description**: 
  - 测试页面构建和初始数据加载
  - 测试科目切换功能
  - 测试答题提交和答案展示
  - 测试收藏切换功能
  - 测试搜索功能
  - 测试题目导航（上一题、下一题、跳转）
- **Acceptance Criteria Addressed**: AC-4
- **Test Requirements**:
  - `programmatic` TR-4.1: 页面构建后显示科目选择和题目
  - `programmatic` TR-4.2: 选择科目后题目列表正确更新
  - `programmatic` TR-4.3: 提交答案后正确显示解析
  - `programmatic` TR-4.4: 搜索关键词后显示匹配题目
- **Notes**: 使用mock的DataManager和ProgressManager

## [x] Task 5: 编写WrongQuestionsPage错题本页面测试
- **Priority**: P1
- **Depends On**: Task 1
- **Description**: 
  - 测试浏览模式下的错题列表渲染
  - 测试重做模式切换
  - 测试标记已掌握功能
  - 测试空数据状态展示
- **Acceptance Criteria Addressed**: AC-5
- **Test Requirements**:
  - `programmatic` TR-5.1: 浏览模式正确显示错题分组
  - `programmatic` TR-5.2: 点击重做按钮切换到练习模式
  - `programmatic` TR-5.3: 标记已掌握后从列表移除
  - `programmatic` TR-5.4: 空数据时显示友好提示
- **Notes**: 使用mock的ProgressManager

## [x] Task 6: 编写ProgressPage进度管理页面测试
- **Priority**: P1
- **Depends On**: Task 1
- **Description**: 
  - 测试总体统计卡渲染
  - 测试各科目进度条显示
  - 测试刷新数据功能
  - 测试重置数据确认对话框
- **Acceptance Criteria Addressed**: AC-6
- **Test Requirements**:
  - `programmatic` TR-6.1: 总体统计卡正确显示答题数、正确率等
  - `programmatic` TR-6.2: 各科目进度条值正确
  - `programmatic` TR-6.3: 点击刷新后数据更新
- **Notes**: 使用mock的DataManager和ProgressManager

## [x] Task 7: 编写MemoryPage背诵模式页面测试
- **Priority**: P1
- **Depends On**: Task 1
- **Description**: 
  - 测试分类筛选功能
  - 测试卡片翻页（上一张、下一张）
  - 测试卡片翻转（正面/背面）
  - 测试打乱顺序功能
  - 测试空数据状态展示
- **Acceptance Criteria Addressed**: AC-7
- **Test Requirements**:
  - `programmatic` TR-7.1: 切换分类后卡片列表正确更新
  - `programmatic` TR-7.2: 翻页后显示正确卡片
  - `programmatic` TR-7.3: 翻转后显示答案
  - `programmatic` TR-7.4: 打乱顺序后卡片顺序变化
- **Notes**: 使用mock的DataManager

## [/] Task 8: 验证UI测试覆盖率≥80%
- **Priority**: P0
- **Depends On**: Task 2-7
- **Description**: 
  - 运行UI层覆盖率分析
  - 识别未覆盖代码
  - 补充测试用例直至达标
- **Acceptance Criteria Addressed**: AC-8
- **Test Requirements**:
  - `programmatic` TR-8.1: `pytest --cov=app/ui` 显示覆盖率≥80%
  - `programmatic` TR-8.2: 所有UI测试通过
- **Notes**: 重点关注核心交互逻辑的覆盖
