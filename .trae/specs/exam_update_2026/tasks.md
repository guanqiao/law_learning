# 2026年法考科目更新 - 实施计划

## [ ] Task 1: 在理论法中新增习近平法治思想内容
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 在questions.py的理论法科目中新增习近平法治思想相关题目（约10题）
  - 在knowledge_points.py的理论法科目中新增习近平法治思想知识点（约2个）
- **Acceptance Criteria Addressed**: AC-1
- **Test Requirements**:
  - `programmatic` TR-1.1: 检查questions.py中理论法科目是否包含习近平法治思想相关题目
  - `programmatic` TR-1.2: 检查knowledge_points.py中理论法科目是否包含习近平法治思想知识点
- **Notes**: 需要确保内容符合官方表述

## [ ] Task 2: 拆分商经法为商法和经济法
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 在questions.py中将商经法内容拆分为商法和经济法两个独立科目
  - 在knowledge_points.py中将商经法内容拆分为商法和经济法两个独立科目
  - 删除原商经法科目
- **Acceptance Criteria Addressed**: AC-2
- **Test Requirements**:
  - `programmatic` TR-2.1: 检查questions.py中是否存在独立的商法和经济法科目
  - `programmatic` TR-2.2: 检查knowledge_points.py中是否存在独立的商法和经济法科目
  - `programmatic` TR-2.3: 检查questions.py中是否已删除商经法科目
- **Notes**: 商法包含公司法、合伙企业法、破产法、票据法、保险法、证券法等；经济法包含反垄断法、反不正当竞争法、消费者权益保护法、产品质量法等

## [ ] Task 3: 新增知识产权法科目
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 在questions.py中新增知识产权法科目，包含至少30道题目
  - 在knowledge_points.py中新增知识产权法科目，包含至少8个知识点
- **Acceptance Criteria Addressed**: AC-3
- **Test Requirements**:
  - `programmatic` TR-3.1: 检查questions.py中是否存在知识产权法科目且题目数量≥30
  - `programmatic` TR-3.2: 检查knowledge_points.py中是否存在知识产权法科目且知识点数量≥8
- **Notes**: 知识产权法包含著作权法、专利法、商标法等内容

## [ ] Task 4: 新增环境资源法科目
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 在questions.py中新增环境资源法科目，包含至少30道题目
  - 在knowledge_points.py中新增环境资源法科目，包含至少8个知识点
- **Acceptance Criteria Addressed**: AC-4
- **Test Requirements**:
  - `programmatic` TR-4.1: 检查questions.py中是否存在环境资源法科目且题目数量≥30
  - `programmatic` TR-4.2: 检查knowledge_points.py中是否存在环境资源法科目且知识点数量≥8
- **Notes**: 环境资源法包含环境保护法、水污染防治法、大气污染防治法、自然资源法等

## [ ] Task 5: 新增劳动与社会保障法科目
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 在questions.py中新增劳动与社会保障法科目，包含至少30道题目
  - 在knowledge_points.py中新增劳动与社会保障法科目，包含至少8个知识点
- **Acceptance Criteria Addressed**: AC-5
- **Test Requirements**:
  - `programmatic` TR-5.1: 检查questions.py中是否存在劳动与社会保障法科目且题目数量≥30
  - `programmatic` TR-5.2: 检查knowledge_points.py中是否存在劳动与社会保障法科目且知识点数量≥8
- **Notes**: 劳动与社会保障法包含劳动法、劳动合同法、社会保险法、劳动争议调解仲裁法等

## [ ] Task 6: 更新系统科目配置
- **Priority**: P1
- **Depends On**: Task 1, Task 2, Task 3, Task 4, Task 5
- **Description**: 
  - 更新 app/data/__init__.py 中的 SUBJECTS 列表，添加新科目并移除商经法
  - 更新 app/ui/notes_page.py 中的 SUBJECTS 列表
  - 定义试卷一和试卷二的科目组成（若系统需要）
  - 试卷一：理论法（含习近平法治思想）、刑法、刑事诉讼法、行政法与行政诉讼法、三国法（国际法部分）
  - 试卷二：民法、知识产权法、商法、经济法、环境资源法、劳动与社会保障法、三国法（国际私法、国际经济法部分）、民事诉讼法（含仲裁制度）
- **Acceptance Criteria Addressed**: AC-6
- **Test Requirements**:
  - `programmatic` TR-6.1: 检查 app/data/__init__.py 中 SUBJECTS 列表是否包含新科目
  - `programmatic` TR-6.2: 检查 app/ui/notes_page.py 中 SUBJECTS 列表是否包含新科目
- **Notes**: 系统中科目列表定义在 app/data/__init__.py 和 app/ui/notes_page.py
