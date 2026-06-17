# 背诵卡片全面扩展 - 实施计划

## [x] Task 1: 创建商法背诵卡片（10张）
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 基于knowledge_points.py中商法的10个知识点创建背诵卡片
  - 包含公司法基本原则、公司设立与资本、公司治理、股东权利、公司合并分立、公司解散清算、证券法、保险法、票据法、破产法等内容
- **Acceptance Criteria Addressed**: AC-1, AC-2, AC-3, AC-4
- **Test Requirements**:
  - `programmatic` TR-1.1: 商法卡片数量 = 10
  - `programmatic` TR-1.2: 所有卡片包含front、back、category、tags四个字段

## [x] Task 2: 创建经济法背诵卡片（8张）
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 基于knowledge_points.py中经济法的8个知识点创建背诵卡片
  - 包含反垄断法、反不正当竞争法、消费者权益保护法、产品质量法、食品安全法、税收征收管理法、银行法、会计法等内容
- **Acceptance Criteria Addressed**: AC-1, AC-2, AC-3, AC-4
- **Test Requirements**:
  - `programmatic` TR-2.1: 经济法卡片数量 = 8
  - `programmatic` TR-2.2: 所有卡片包含front、back、category、tags四个字段

## [x] Task 3: 创建知识产权法背诵卡片（8张）
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 基于knowledge_points.py中知识产权法的8个知识点创建背诵卡片
  - 包含著作权法、专利权法、商标权法、反不正当竞争法中的商业秘密、集成电路布图设计、植物新品种、地理标志、域名等内容
- **Acceptance Criteria Addressed**: AC-1, AC-2, AC-3, AC-4
- **Test Requirements**:
  - `programmatic` TR-3.1: 知识产权法卡片数量 = 8
  - `programmatic` TR-3.2: 所有卡片包含front、back、category、tags四个字段

## [x] Task 4: 创建劳动与社会保障法背诵卡片（8张）
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 基于knowledge_points.py中劳动与社会保障法的8个知识点创建背诵卡片
  - 包含劳动法、劳动合同法、社会保险法、工伤保险条例、劳动争议调解仲裁法、就业促进法、劳动监察、工会法等内容
- **Acceptance Criteria Addressed**: AC-1, AC-2, AC-3, AC-4
- **Test Requirements**:
  - `programmatic` TR-4.1: 劳动与社会保障法卡片数量 = 8
  - `programmatic` TR-4.2: 所有卡片包含front、back、category、tags四个字段

## [x] Task 5: 创建环境资源法背诵卡片（8张）
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 基于knowledge_points.py中环境资源法的8个知识点创建背诵卡片
  - 包含环境保护法、环境影响评价法、大气污染防治法、水污染防治法、固体废物污染环境防治法、环境噪声污染防治法、自然资源法、生态保护法等内容
- **Acceptance Criteria Addressed**: AC-1, AC-2, AC-3, AC-4
- **Test Requirements**:
  - `programmatic` TR-5.1: 环境资源法卡片数量 = 8
  - `programmatic` TR-5.2: 所有卡片包含front、back、category、tags四个字段

## [x] Task 6: 创建司法制度背诵卡片（8张）
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 基于knowledge_points.py中司法制度的8个知识点创建背诵卡片
  - 包含审判制度、检察制度、律师制度、公证制度、仲裁制度、人民调解制度、司法职业道德、法律职业资格等内容
- **Acceptance Criteria Addressed**: AC-1, AC-2, AC-3, AC-4
- **Test Requirements**:
  - `programmatic` TR-6.1: 司法制度卡片数量 = 8
  - `programmatic` TR-6.2: 所有卡片包含front、back、category、tags四个字段

## [x] Task 7: 创建国际法背诵卡片（8张）
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 基于knowledge_points.py中国际法的8个知识点创建背诵卡片
  - 包含国际法基本原则、国家主权与基本权利、国际条约法、国际人权法、国际争端解决、国际组织法、海洋法、空间法等内容
- **Acceptance Criteria Addressed**: AC-1, AC-2, AC-3, AC-4
- **Test Requirements**:
  - `programmatic` TR-7.1: 国际法卡片数量 = 8
  - `programmatic` TR-7.2: 所有卡片包含front、back、category、tags四个字段

## [x] Task 8: 删除旧科目卡片并调整理论法卡片数量
- **Priority**: P1
- **Depends On**: Task 1-7
- **Description**: 
  - 删除"三国法"科目9张卡片（已由国际法替代）
  - 删除"商经法"科目9张卡片（已由商法、经济法、知识产权法、劳动法替代）
  - 将理论法从11张调整为9张，删除重复内容的卡片
- **Acceptance Criteria Addressed**: AC-2, AC-3
- **Test Requirements**:
  - `programmatic` TR-8.1: 理论法卡片数量 = 9
  - `programmatic` TR-8.2: 不存在"三国法"和"商经法"科目卡片

## [x] Task 9: 更新文件头注释和验证数据完整性
- **Priority**: P1
- **Depends On**: Task 1-8
- **Description**: 
  - 更新memory_cards.py文件头注释，反映13个科目、112张卡片的新统计
  - 运行验证脚本确认总卡片数为112张，13个科目
- **Acceptance Criteria Addressed**: AC-1, AC-2, AC-3, AC-4
- **Test Requirements**:
  - `programmatic` TR-9.1: 总卡片数 = 112
  - `programmatic` TR-9.2: 科目数量 = 13
  - `programmatic` TR-9.3: 每科卡片数与知识点数一致

## [x] Task 10: 运行测试确保无回归问题
- **Priority**: P1
- **Depends On**: Task 9
- **Description**: 
  - 运行项目测试套件，确保新增卡片不影响现有功能
- **Acceptance Criteria Addressed**: AC-5
- **Test Requirements**:
  - `programmatic` TR-10.1: 所有测试通过
