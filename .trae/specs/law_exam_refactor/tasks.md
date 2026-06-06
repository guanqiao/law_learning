# 2026法考辅助学习助手 - 实施计划

## [x] 任务0: 规划与文档
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 分析现有代码和数据结构
  - 制定 spec.md, tasks.md, checklist.md
  - 确认8大科目和数据规模目标
- **Acceptance Criteria Addressed**: AC-1, AC-12
- **Test Requirements**:
  - `programmatic` TR-0.1: 文档文件存在于 .trae/specs/law_exam_refactor/
  - `human-judgement` TR-0.2: 文档覆盖架构、数据、功能三方面规划
- **Notes**: 已完成

## [ ] 任务1: 创建模块化目录结构
- **Priority**: P0
- **Depends On**: 任务0
- **Description**: 
  - 创建 `app/` 主包目录，包含 `__init__.py`
  - 创建 `app/data/` 子包：放置题库、知识点、背诵卡片数据
  - 创建 `app/core/` 子包：放置 DataManager、AppState、ProgressManager 等核心逻辑
  - 创建 `app/ui/` 子包：放置主框架和各功能页面类
  - 创建根入口 `main.py` 作为启动脚本
  - 保留旧文件 `law_exam_app.py` 和 `data.py` 作为备份但不再被引用
- **Acceptance Criteria Addressed**: AC-1, AC-12
- **Test Requirements**:
  - `programmatic` TR-1.1: `python main.py` 能正常启动且无 import 错误
  - `programmatic` TR-1.2: 目录结构包含 app/data/, app/core/, app/ui/
  - `human-judgement` TR-1.3: 各子模块职责清晰，无循环依赖
- **Notes**: 数据文件应保持 Python 模块形式，不使用外部 JSON 文件存储内置数据

## [ ] 任务2: 扩充题库数据（8大科目200+题）
- **Priority**: P0
- **Depends On**: 任务1
- **Description**: 
  - 重构数据结构：题目增加 `subject`（科目）、`chapter`（章节）、`difficulty`（难度1-5）字段
  - 原有5科（民法、刑法、行政法、民诉、刑诉）每科扩充到20-30题
  - 新增3科：理论法（含法理学、宪法、中国法律史、司法制度）、三国法（国际法、国际私法、国际经济法）、商经法（公司法、合伙法、破产法、劳动法等），每科20-30题
  - 题型支持：单选、多选、不定项选
  - 每道题须有完整选项、标准答案、解析说明
  - 数据文件：`app/data/questions.py`
- **Acceptance Criteria Addressed**: AC-3
- **Test Requirements**:
  - `programmatic` TR-2.1: 总题数 >= 200，8科目全部有数据
  - `programmatic` TR-2.2: 每科目题数 >= 20
  - `programmatic` TR-2.3: 每题数据结构完整（id, subject, chapter, type, question, options, answer, explanation, difficulty）
  - `human-judgement` TR-2.4: 题目内容合理，解析具有教学价值
- **Notes**: 题目为教学示例性质，避免直接抄录真题

## [ ] 任务3: 扩充知识点数据（40+）
- **Priority**: P0
- **Depends On**: 任务1
- **Description**: 
  - 为8大科目每个创建核心知识点列表
  - 每科5-8个知识点，总计40+
  - 知识点包含 `title`（标题）、`content`（核心内容）、`key_points`（要点列表）、`related_law`（关联法条）字段
  - 数据文件：`app/data/knowledge_points.py`
- **Acceptance Criteria Addressed**: AC-4
- **Test Requirements**:
  - `programmatic` TR-3.1: 知识点总数 >= 40
  - `programmatic` TR-3.2: 每科目知识点数 >= 5
  - `human-judgement` TR-3.3: 知识点内容完整，具有学习价值
- **Notes**: 知识点应与题库题目关联，便于学习时查阅

## [ ] 任务4: 扩充背诵卡片数据（60+）
- **Priority**: P1
- **Depends On**: 任务1
- **Description**: 
  - 为8大科目创建背诵卡片
  - 每科5-8张，总计60+
  - 卡片格式：`front`（正面问题/概念）、`back`（背面答案/定义）、`category`（科目）、`tags`（标签）
  - 数据文件：`app/data/memory_cards.py`
- **Acceptance Criteria Addressed**: AC-5
- **Test Requirements**:
  - `programmatic` TR-4.1: 卡片总数 >= 60
  - `programmatic` TR-4.2: 每科目卡片数 >= 5
  - `human-judgement` TR-4.3: 卡片内容简洁，适合背诵
- **Notes**: 卡片应侧重于法考高频考点和易混淆概念

## [ ] 任务5: 实现核心业务层（DataManager, ProgressManager）
- **Priority**: P0
- **Depends On**: 任务2, 任务3, 任务4
- **Description**: 
  - `DataManager`: 统一数据访问，提供 `get_questions(subject=None)`, `get_knowledge_points(subject=None)`, `get_memory_cards(category=None)` 等查询接口
  - `ProgressManager`: 进度管理，提供 `record_answer(question_id, is_correct)`, `get_subject_progress(subject)`, `get_wrong_questions()`, `get_favorites()` 等方法
  - `AppState`: 全局状态，记录当前页面、当前科目、用户设置
  - 数据持久化：`~/.law_exam_app/progress.json`, `notes.json`, `wrong_questions.json`, `favorites.json`
  - 文件：`app/core/data_manager.py`, `app/core/progress_manager.py`, `app/core/app_state.py`
- **Acceptance Criteria Addressed**: AC-2, AC-10
- **Test Requirements**:
  - `programmatic` TR-5.1: DataManager 能正确返回各科目数据
  - `programmatic` TR-5.2: ProgressManager 读写 JSON 文件正确
  - `programmatic` TR-5.3: 读取旧版本数据文件不崩溃（向后兼容）
  - `human-judgement` TR-5.4: 代码结构清晰，方法命名规范
- **Notes**: 需处理旧版数据格式迁移

## [ ] 任务6: 实现UI层 - 主框架和通用组件
- **Priority**: P0
- **Depends On**: 任务5
- **Description**: 
  - `MainFrame`: 主窗口框架，包含顶部标题栏、左侧导航、内容区域、底部状态栏
  - `BasePage`: 抽象基类页面，提供 `build()`、`refresh()` 等通用方法
  - 统一主题和颜色配置
  - 提供统一的导航切换方法
  - 文件：`app/ui/main_frame.py`, `app/ui/base_page.py`, `app/ui/theme.py`
- **Acceptance Criteria Addressed**: AC-9, AC-11
- **Test Requirements**:
  - `programmatic` TR-6.1: 主窗口启动正常，尺寸符合要求
  - `human-judgement` TR-6.2: 导航切换流畅，样式统一
- **Notes**: 保持现有蓝色主题，不引入第三方UI库

## [ ] 任务7: 实现题库练习页面（重构）
- **Priority**: P0
- **Depends On**: 任务6
- **Description**: 
  - `PracticePage`: 继承 `BasePage`
  - 支持8科目选择、题型筛选
  - 题目展示、选项选择、提交答案、显示解析
  - 收藏、错题记录（调用 ProgressManager）
  - 文件：`app/ui/practice_page.py`
- **Acceptance Criteria Addressed**: AC-9, AC-11
- **Test Requirements**:
  - `programmatic` TR-7.1: 8科目都能正常加载题目
  - `programmatic` TR-7.2: 答案提交和解析显示正确
  - `human-judgement` TR-7.3: 交互流畅，布局美观
- **Notes**: 保持原有"上一题/下一题"交互

## [ ] 任务8: 实现知识点笔记页面（重构）
- **Priority**: P1
- **Depends On**: 任务6
- **Description**: 
  - `NotesPage`: 继承 `BasePage`
  - 左侧科目列表、中间知识点列表、右侧内容展示和编辑区
  - 支持添加个人笔记并保存（调用 ProgressManager）
  - 文件：`app/ui/notes_page.py`
- **Acceptance Criteria Addressed**: AC-9
- **Test Requirements**:
  - `programmatic` TR-8.1: 8科目知识点都能正常加载
  - `programmatic` TR-8.2: 笔记保存/读取正确
  - `human-judgement` TR-8.3: 三栏布局合理，内容易读
- **Notes**: 保留原有富文本编辑区

## [ ] 任务9: 实现进度管理页面（重构）
- **Priority**: P1
- **Depends On**: 任务6
- **Description**: 
  - `ProgressPage`: 继承 `BasePage`
  - 展示总体进度、各科目进度条、正确率统计
  - 展示错题数量、收藏数量、笔记数量
  - 文件：`app/ui/progress_page.py`
- **Acceptance Criteria Addressed**: AC-9
- **Test Requirements**:
  - `programmatic` TR-9.1: 进度条数值正确
  - `programmatic` TR-9.2: 统计数据与数据层一致
  - `human-judgement` TR-9.3: 可视化效果清晰
- **Notes**: 使用 ttk.Progressbar

## [ ] 任务10: 实现背诵模式页面（重构）
- **Priority**: P1
- **Depends On**: 任务6
- **Description**: 
  - `MemoryPage`: 继承 `BasePage`
  - 支持科目筛选、随机打乱、翻卡查看答案
  - 文件：`app/ui/memory_page.py`
- **Acceptance Criteria Addressed**: AC-9
- **Test Requirements**:
  - `programmatic` TR-10.1: 60+卡片能正常加载
  - `programmatic` TR-10.2: 分类筛选和随机打乱功能正常
  - `human-judgement` TR-10.3: 卡片翻转动效直观
- **Notes**: 卡片正面/背面切换应保持清晰的视觉区分

## [ ] 任务11: 新增模拟考试页面
- **Priority**: P0
- **Depends On**: 任务6
- **Description**: 
  - `ExamPage`: 继承 `BasePage`
  - 支持设置：科目（单/多/全部）、题数（10/20/30/50）、时长（不限/15min/30min/45min）
  - 答题界面：显示倒计时、进度、题目和选项
  - 结果报告：得分、正确数/错误数、错题列表、每题解析
  - 文件：`app/ui/exam_page.py`
- **Acceptance Criteria Addressed**: AC-6, AC-11
- **Test Requirements**:
  - `programmatic` TR-11.1: 倒计时功能正确（到0自动提交）
  - `programmatic` TR-11.2: 得分计算与答题记录一致
  - `human-judgement` TR-11.3: 考试设置界面清晰，报告易读
- **Notes**: 参考现有题库练习页面的答题逻辑

## [ ] 任务12: 新增错题本专项练习页面
- **Priority**: P1
- **Depends On**: 任务6
- **Description**: 
  - `WrongQuestionsPage`: 继承 `BasePage`
  - 展示所有错题列表（按科目分组、可展开查看）
  - 支持从错题本中重新练习（重做模式）
  - 支持标记"已掌握"后从错题本移除
  - 文件：`app/ui/wrong_questions_page.py`
- **Acceptance Criteria Addressed**: AC-7
- **Test Requirements**:
  - `programmatic` TR-12.1: 从 ProgressManager 读取错题数据正确
  - `programmatic` TR-12.2: 标记"已掌握"后从错题本删除且持久化
  - `human-judgement` TR-12.3: 列表和重做交互流畅
- **Notes**: 重做逻辑复用 PracticePage 的答题逻辑

## [ ] 任务13: 新增搜索功能（跨页面集成）
- **Priority**: P1
- **Depends On**: 任务7, 任务8
- **Description**: 
  - 在题库练习页面集成搜索框：关键词搜索题目内容
  - 在知识点页面集成搜索框：关键词搜索知识点
  - 支持简单的子字符串匹配（不分大小写）
  - 高亮匹配关键词（可选）
  - 文件：集成到已有页面，工具函数 `app/ui/utils.py`
- **Acceptance Criteria Addressed**: AC-8
- **Test Requirements**:
  - `programmatic` TR-13.1: 输入关键词能返回匹配结果
  - `programmatic` TR-13.2: 无匹配时有友好提示
  - `human-judgement` TR-13.3: 搜索框集成自然，不破坏页面布局
- **Notes**: 搜索为简单前端过滤，不使用搜索引擎库

## [ ] 任务14: 主入口与导航整合
- **Priority**: P0
- **Depends On**: 任务7, 8, 9, 10, 11, 12
- **Description**: 
  - `main.py` 或 `app/main.py` 创建 App 实例
  - 左侧导航整合7个页面：题库练习、知识点笔记、进度管理、背诵模式、模拟考试、错题本练习
  - 导航高亮当前页面
  - 文件：`main.py`
- **Acceptance Criteria Addressed**: AC-9, AC-11
- **Test Requirements**:
  - `programmatic` TR-14.1: 所有页面能通过导航正常切换
  - `human-judgement` TR-14.2: 导航样式统一、交互一致
- **Notes**: 导航页面顺序应合理（核心功能在前）

## [ ] 任务15: 集成测试与缺陷修复
- **Priority**: P0
- **Depends On**: 任务14
- **Description**: 
  - 完整走查所有页面功能
  - 测试数据持久化（关闭重启后数据保留）
  - 测试边缘情况：空数据、大数据量、异常输入
  - 验证启动时间 < 3 秒
  - 修复发现的缺陷
- **Acceptance Criteria Addressed**: AC-9, AC-10, AC-11, AC-12
- **Test Requirements**:
  - `programmatic` TR-15.1: 应用启动无错误日志
  - `programmatic` TR-15.2: 冷启动时间 < 3s（手工计时）
  - `human-judgement` TR-15.3: 所有核心功能能正常完成一次完整流程
  - `human-judgement` TR-15.4: 关闭并重新打开应用，数据保留
- **Notes**: 此任务是质量保证，不应省略

---

**任务依赖图（简化）**:

```
任务0 (规划)
  └─> 任务1 (目录结构)
        ├─> 任务2 (题库数据) ─┐
        ├─> 任务3 (知识点)   ──┼─> 任务5 (核心层) ─┐
        └─> 任务4 (背诵卡)   ─┘                     │
                                                     │
  ┌──────────────────────────────────────────────────┘
  │
  └─> 任务6 (UI主框架)
        ├─> 任务7 (题库练习) ─┐
        ├─> 任务8 (知识点)   ─┤
        ├─> 任务9 (进度管理) ─┤
        ├─> 任务10 (背诵)    ─┼─> 任务13 (搜索集成)
        ├─> 任务11 (模拟考试) │
        └─> 任务12 (错题本)  ─┘
                           └─> 任务14 (主入口整合) ─> 任务15 (测试)
```

**预计工作量**: 任务2-4（数据扩充）占总工作量约 50%，任务5-12（代码）占 45%，任务13-15（集成测试）占 5%
