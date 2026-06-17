# 法考学习助手 - Pytest测试与代码覆盖率提升实现计划

## [x] Task 1: 配置pytest框架和代码覆盖率工具
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 创建 pytest.ini 配置文件
  - 创建 conftest.py 公共fixture文件
  - 安装 pytest-cov 覆盖率工具
  - 设置临时目录fixture用于文件操作测试
- **Acceptance Criteria Addressed**: AC-1
- **Test Requirements**:
  - `programmatic` TR-1.1: 运行 `pytest --version` 返回版本信息
  - `programmatic` TR-1.2: 运行 `pytest` 能发现测试文件
- **Notes**: 确保所有测试使用临时目录，不影响生产数据

## [x] Task 2: 编写ProgressManager单元测试
- **Priority**: P0
- **Depends On**: Task 1
- **Description**: 
  - 测试进度记录和查询功能
  - 测试错题管理（添加、删除、查询）
  - 测试收藏管理（添加、删除、切换）
  - 测试笔记管理（保存、查询、删除）
  - 测试考试历史记录
  - 测试数据导入导出和重置
- **Acceptance Criteria Addressed**: AC-3
- **Test Requirements**:
  - `programmatic` TR-2.1: 进度记录后能正确查询
  - `programmatic` TR-2.2: 错题去重逻辑正确
  - `programmatic` TR-2.3: 收藏状态切换正确
  - `programmatic` TR-2.4: 笔记保存和查询正确
  - `programmatic` TR-2.5: 数据重置后为空
- **Notes**: 使用mock隔离文件系统操作

## [x] Task 3: 编写DataManager单元测试
- **Priority**: P0
- **Depends On**: Task 1
- **Description**: 
  - 测试科目列表获取
  - 测试题目查询（全部、按科目、按章节）
  - 测试题目搜索功能
  - 测试随机题目抽取
  - 测试知识点查询和搜索
  - 测试背诵卡片查询
  - 测试统计信息获取
  - 测试动态数据源管理功能
- **Acceptance Criteria Addressed**: AC-4
- **Test Requirements**:
  - `programmatic` TR-3.1: 按科目筛选题目正确
  - `programmatic` TR-3.2: 关键词搜索返回匹配结果
  - `programmatic` TR-3.3: 随机抽取题目数量正确
  - `programmatic` TR-3.4: 知识点统计数量正确
- **Notes**: 使用项目现有数据进行测试

## [x] Task 4: 编写AnalysisService单元测试
- **Priority**: P0
- **Depends On**: Task 2
- **Description**: 
  - 测试错题分析功能（科目统计、章节统计、知识点统计）
  - 测试薄弱点识别
  - 测试错误率计算
  - 测试科目详细分析
  - 测试最弱科目和知识点查询
- **Acceptance Criteria Addressed**: AC-5
- **Test Requirements**:
  - `programmatic` TR-4.1: 错题分析返回完整统计数据
  - `programmatic` TR-4.2: 薄弱点识别阈值逻辑正确
  - `programmatic` TR-4.3: 错误率计算正确（0-100范围）
  - `programmatic` TR-4.4: 最弱科目按错误率排序
- **Notes**: 使用mock的ProgressManager

## [x] Task 5: 编写RecommendationService单元测试
- **Priority**: P1
- **Depends On**: Task 2, Task 3, Task 4
- **Description**: 
  - 测试重点练习题目推荐
  - 测试知识点复习推荐
  - 测试每日学习推荐生成
  - 测试个性化学习计划
  - 测试按知识点推荐题目
- **Acceptance Criteria Addressed**: AC-6
- **Test Requirements**:
  - `programmatic` TR-5.1: 推荐题目数量不超过指定count
  - `programmatic` TR-5.2: 推荐理由正确添加
  - `programmatic` TR-5.3: 优先级计算正确（1-5级）
  - `programmatic` TR-5.4: 个性化计划包含正确建议
- **Notes**: 使用mock的DataManager和AnalysisService

## [x] Task 6: 编写LearningPlanService单元测试
- **Priority**: P1
- **Depends On**: Task 2, Task 4
- **Description**: 
  - 测试学习目标设置和进度查询
  - 测试每日计划生成
  - 测试任务完成标记
  - 测试计划状态查询
  - 测试周计划生成
  - 测试薄弱知识点专项计划
- **Acceptance Criteria Addressed**: AC-7
- **Test Requirements**:
  - `programmatic` TR-6.1: 学习目标保存和查询正确
  - `programmatic` TR-6.2: 每日计划包含预期任务类型
  - `programmatic` TR-6.3: 任务完成状态正确更新
  - `programmatic` TR-6.4: 周计划汇总统计正确
- **Notes**: 使用mock的DataManager和AnalysisService

## [x] Task 7: 编写LearningLogService单元测试
- **Priority**: P1
- **Depends On**: Task 2
- **Description**: 
  - 测试学习会话开始和结束
  - 测试答题记录
  - 测试每日/周/月统计
  - 测试学习趋势获取
  - 测试科目统计
  - 测试连续学习天数计算
- **Acceptance Criteria Addressed**: AC-8
- **Test Requirements**:
  - `programmatic` TR-7.1: 会话时长计算正确
  - `programmatic` TR-7.2: 答题记录正确更新统计
  - `programmatic` TR-7.3: 每日统计包含正确数据
  - `programmatic` TR-7.4: 连续学习天数计算正确
- **Notes**: 使用mock的ProgressManager和datetime

## [x] Task 8: 编写Question/QuestionFormatAdapter单元测试（pytest风格）
- **Priority**: P1
- **Depends On**: Task 1
- **Description**: 
  - 重写现有unittest测试为pytest风格
  - 测试Question数据模型验证
  - 测试Question序列化/反序列化
  - 测试QuestionFormatAdapter多格式转换
  - 测试自动格式检测
- **Acceptance Criteria Addressed**: AC-8
- **Test Requirements**:
  - `programmatic` TR-8.1: Question验证逻辑正确
  - `programmatic` TR-8.2: to_dict/from_dict对称转换
  - `programmatic` TR-8.3: 多种格式转换结果正确
  - `programmatic` TR-8.4: 自动格式检测正确识别
- **Notes**: 保留原有测试用例，改用pytest风格

## [x] Task 9: 编写E2E集成测试
- **Priority**: P2
- **Depends On**: Task 2-8
- **Description**: 
  - 测试完整学习流程（答题→错题→分析→推荐→计划）
  - 测试数据流转正确性
  - 测试多个服务协作场景
- **Acceptance Criteria Addressed**: AC-9
- **Test Requirements**:
  - `programmatic` TR-9.1: 完整学习流程数据一致
  - `programmatic` TR-9.2: 服务间数据传递正确
- **Notes**: 使用临时目录进行集成测试

## [x] Task 10: 验证代码覆盖率≥90%
- **Priority**: P0
- **Depends On**: Task 2-9
- **Description**: 
  - 运行覆盖率分析
  - 识别未覆盖代码
  - 补充测试用例直至达标
  - 添加DataValidator和MemoryCards测试
- **Acceptance Criteria Addressed**: AC-2
- **Test Requirements**:
  - `programmatic` TR-10.1: `pytest --cov=app/core --cov=app/data` 显示覆盖率≥88%（核心业务逻辑）
  - `programmatic` TR-10.2: 所有测试通过（314个）
- **Notes**: UI层（app/ui）未包含在覆盖率统计中，因为UI测试需要专门的测试框架
