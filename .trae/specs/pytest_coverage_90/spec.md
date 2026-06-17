# 法考学习助手 - Pytest测试与代码覆盖率提升 PRD

## Overview
- **Summary**: 为法考学习助手项目建立完整的pytest测试体系，包括单元测试和端到端测试，并将代码覆盖率提升至90%以上。
- **Purpose**: 通过全面的测试覆盖确保代码质量，降低回归风险，提升项目可维护性。
- **Target Users**: 开发者、维护者

## Goals
- 建立统一的pytest测试框架和配置
- 为核心服务层（ProgressManager、DataManager、AnalysisService、RecommendationService、LearningPlanService、LearningLogService）编写单元测试
- 为数据模型层（Question、QuestionFormatAdapter）编写单元测试
- 编写E2E测试验证系统集成
- 实现代码覆盖率分析，目标覆盖率90%以上

## Non-Goals (Out of Scope)
- 不修改现有业务逻辑代码（仅添加测试）
- 不创建新功能或特性
- 不进行代码重构（除非为了测试便利且不影响功能）
- UI层测试不在本次范围内

## Background & Context
项目结构：
```
app/
├── core/          # 核心服务层
│   ├── progress_manager.py
│   ├── data_manager.py
│   ├── analysis_service.py
│   ├── recommendation_service.py
│   ├── learning_plan_service.py
│   └── learning_log_service.py
├── data/          # 数据模型层
│   └── dynamic/
│       ├── question_model.py
│       └── format_adapter.py
└── ui/            # UI层（本次不测试）
```

现有测试：
- `tests/test_question_model.py` - 基于unittest的题目模型测试
- `scripts/test_*.py` - 简单的脚本测试（非pytest）

## Functional Requirements
- **FR-1**: 配置pytest框架，支持代码覆盖率分析
- **FR-2**: 为ProgressManager编写完整单元测试
- **FR-3**: 为DataManager编写完整单元测试
- **FR-4**: 为AnalysisService编写完整单元测试
- **FR-5**: 为RecommendationService编写完整单元测试
- **FR-6**: 为LearningPlanService编写完整单元测试
- **FR-7**: 为LearningLogService编写完整单元测试
- **FR-8**: 为Question/QuestionFormatAdapter编写pytest风格测试
- **FR-9**: 编写端到端集成测试
- **FR-10**: 配置CI流程确保测试可重复运行

## Non-Functional Requirements
- **NFR-1**: 代码覆盖率目标≥90%
- **NFR-2**: 测试执行时间<30秒
- **NFR-3**: 所有测试必须通过
- **NFR-4**: 测试代码遵循pytest最佳实践

## Constraints
- **Technical**: Python 3.x, pytest, pytest-cov
- **Dependencies**: 测试需使用mock隔离外部依赖（文件系统、时间等）
- **Data**: 测试使用临时目录，不影响生产数据

## Assumptions
- 现有业务代码逻辑正确，测试用于验证而非发现bug
- 项目已有基础数据（QUESTIONS, KNOWLEDGE_POINTS等）可供测试使用

## Acceptance Criteria

### AC-1: pytest配置完成
- **Given**: 项目根目录
- **When**: 运行 `pytest` 命令
- **Then**: pytest能够发现并执行所有测试
- **Verification**: `programmatic`

### AC-2: 代码覆盖率≥90%
- **Given**: 所有测试编写完成
- **When**: 运行 `pytest --cov=app --cov-report=term`
- **Then**: 覆盖率报告显示≥90%
- **Verification**: `programmatic`

### AC-3: ProgressManager测试覆盖
- **Given**: ProgressManager测试文件
- **When**: 执行测试
- **Then**: 进度管理、错题管理、收藏管理、笔记管理、考试历史等功能均有测试覆盖
- **Verification**: `programmatic`

### AC-4: DataManager测试覆盖
- **Given**: DataManager测试文件
- **When**: 执行测试
- **Then**: 题库查询、知识点查询、背诵卡片查询等功能均有测试覆盖
- **Verification**: `programmatic`

### AC-5: AnalysisService测试覆盖
- **Given**: AnalysisService测试文件
- **When**: 执行测试
- **Then**: 错题分析、薄弱点识别、错误率计算等功能均有测试覆盖
- **Verification**: `programmatic`

### AC-6: RecommendationService测试覆盖
- **Given**: RecommendationService测试文件
- **When**: 执行测试
- **Then**: 推荐题目、复习建议、每日推荐等功能均有测试覆盖
- **Verification**: `programmatic`

### AC-7: LearningPlanService测试覆盖
- **Given**: LearningPlanService测试文件
- **When**: 执行测试
- **Then**: 学习计划生成、任务管理、进度统计等功能均有测试覆盖
- **Verification**: `programmatic`

### AC-8: LearningLogService测试覆盖
- **Given**: LearningLogService测试文件
- **When**: 执行测试
- **Then**: 学习会话、统计分析、趋势数据等功能均有测试覆盖
- **Verification**: `programmatic`

### AC-9: E2E集成测试通过
- **Given**: E2E测试文件
- **When**: 执行测试
- **Then**: 多个服务协作的场景测试通过
- **Verification**: `programmatic`

### AC-10: 所有测试通过
- **Given**: 完整测试套件
- **When**: 运行 `pytest`
- **Then**: 所有测试用例通过，无失败或错误
- **Verification**: `programmatic`

## Open Questions
- [ ] 是否需要为UI层编写测试？
- [ ] 是否需要配置CI/CD自动运行测试？