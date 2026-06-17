# 法考题库动态获取方案 - 产品需求文档

## Overview
- **Summary**: 深入分析当前法考学习应用的题库架构，研究并设计动态获取法考题库的完整方案，包括多种数据源接入、数据格式标准化、本地缓存与远程同步机制。
- **Purpose**: 解决当前题库硬编码在代码中的局限性，实现题库的动态扩展、更新和多来源整合，提升应用的灵活性和可维护性。
- **Target Users**: 法考学习应用的开发者和维护者，以及最终用户（受益于更丰富的题目资源）。

## Goals
- [ ] 分析当前题库架构的优缺点和局限性
- [ ] 设计支持多种数据源的动态题库获取框架
- [ ] 实现标准化的数据接口，支持本地文件、远程API、第三方题库等多种来源
- [ ] 建立题库更新机制，支持增量更新和版本管理
- [ ] 保证向后兼容性，不破坏现有功能

## Non-Goals (Out of Scope)
- [ ] 不涉及具体的第三方题库API对接（仅设计接口规范）
- [ ] 不实现题库内容的自动生成（如AI出题）
- [ ] 不修改UI界面（仅修改数据层和核心逻辑）
- [ ] 不涉及用户数据的迁移或格式变更

## Background & Context

### 当前题库架构分析

**数据存储方式**:
- 主题库: `app/data/questions.py` - 硬编码的Python字典，包含8大科目，每科30题，总计240题
- 分科题库: `app/data/questions/` 目录下的独立模块（如 `minfa.py`, `xingfa.py` 等），采用不同的数据格式

**数据格式差异**:
| 字段 | `questions.py` | `questions/*.py` |
|------|----------------|------------------|
| 答案说明 | `explanation` | `analysis` |
| 选项格式 | 纯文本列表 | 字典列表 `{"label": "A", "text": "..."}` |
| 难度级别 | 有 (`difficulty`) | 无 |
| 章节信息 | 有 (`chapter`) | 无 |
| 题目ID | 有 (`id`) | 无 |

**核心组件**:
- `DataManager` (`app/core/data_manager.py`): 统一数据访问层，从静态数据源加载题目
- `ProgressManager` (`app/core/progress_manager.py`): 用户进度、错题、收藏管理
- `AppState` (`app/core/app_state.py`): 应用全局状态管理

**当前架构的局限性**:
1. **硬编码问题**: 题目数据直接写在Python代码中，更新需要修改代码并重新部署
2. **数据量有限**: 固定240题，无法扩展
3. **格式不统一**: 存在两种不同的数据格式，增加维护成本
4. **无版本管理**: 无法追踪题库版本，更新时可能导致用户进度数据失效
5. **无增量更新**: 更新题库需要替换全部数据
6. **无法动态扩展**: 无法从外部数据源获取新题目

### 技术栈
- Python 3.x
- 本地文件系统存储（JSON格式）
- 无数据库依赖（轻量级设计）

## Functional Requirements

### FR-1: 多数据源支持
- **FR-1.1**: 支持从本地文件系统加载题库（JSON/CSV/Excel）
- **FR-1.2**: 支持从远程API获取题库数据
- **FR-1.3**: 支持从分科模块（现有 `questions/*.py`）加载题目
- **FR-1.4**: 支持数据源的配置化管理，通过配置文件指定数据源

### FR-2: 数据格式标准化
- **FR-2.1**: 定义统一的题目数据格式标准
- **FR-2.2**: 实现数据格式转换适配器，自动将不同格式转换为标准格式
- **FR-2.3**: 支持题目数据的验证和清理

### FR-3: 题库更新机制
- **FR-3.1**: 支持增量更新，只下载新增或修改的题目
- **FR-3.2**: 支持版本管理，记录题库版本号
- **FR-3.3**: 支持自动更新检查，定期检测远程题库更新
- **FR-3.4**: 支持手动触发更新

### FR-4: 本地缓存策略
- **FR-4.1**: 实现本地缓存，减少远程API调用
- **FR-4.2**: 缓存失效机制，支持时间戳和版本号验证
- **FR-4.3**: 离线模式支持，缓存数据可在无网络时使用

### FR-5: 向后兼容性
- **FR-5.1**: 兼容现有的 `questions.py` 数据格式
- **FR-5.2**: 兼容现有的用户进度数据（`progress.json`, `wrong_questions.json`）
- **FR-5.3**: `DataManager` 的公共API保持不变

## Non-Functional Requirements

### NFR-1: 性能要求
- **NFR-1.1**: 题库加载时间 < 2秒（本地缓存）
- **NFR-1.2**: 远程API调用超时 < 10秒
- **NFR-1.3**: 内存占用 < 50MB（1000道题目）

### NFR-2: 可靠性要求
- **NFR-2.1**: 网络异常时自动降级到本地缓存
- **NFR-2.2**: 数据格式错误时提供清晰的错误信息
- **NFR-2.3**: 更新失败时回滚到上一个有效版本

### NFR-3: 可扩展性要求
- **NFR-3.1**: 数据源插件化设计，新增数据源只需实现接口
- **NFR-3.2**: 配置化管理，无需修改代码即可切换数据源

### NFR-4: 安全性要求
- **NFR-4.1**: 远程API调用支持HTTPS
- **NFR-4.2**: 敏感配置信息（如API密钥）不硬编码
- **NFR-4.3**: 数据传输和存储支持基本的校验（如MD5/SHA256）

## Constraints

### Technical
- **CT-1**: 保持轻量级，不引入数据库依赖
- **CT-2**: 兼容Python 3.8+（当前项目使用Python 3.12）
- **CT-3**: 保持现有 `DataManager` API不变

### Business
- **CB-1**: 优先使用免费或低成本的数据源
- **CB-2**: 题库更新频率可配置（默认每周检查一次）

### Dependencies
- **CD-1**: `requests` 库（用于远程API调用）
- **CD-2**: `pandas` 库（可选，用于CSV/Excel解析）
- **CD-3**: `jsonschema` 库（用于数据验证）

## Assumptions

- [ ] 远程题库API遵循RESTful设计规范
- [ ] 题库数据量在可预见的未来保持在10000道以内
- [ ] 用户网络环境基本稳定（支持离线使用）
- [ ] 现有用户进度数据使用 `subject_id` 作为关联键

## Acceptance Criteria

### AC-1: 多数据源加载
- **Given**: 配置文件中指定了多个数据源（本地JSON、远程API、分科模块）
- **When**: 应用启动并调用 `DataManager.get_questions()`
- **Then**: 返回合并后的题目列表，包含所有数据源的题目
- **Verification**: `programmatic`

### AC-2: 数据格式标准化
- **Given**: 不同数据源使用不同的字段命名（如 `analysis` vs `explanation`）
- **When**: 通过 `DataManager` 获取题目
- **Then**: 所有题目使用统一的标准格式，字段名一致
- **Verification**: `programmatic`

### AC-3: 增量更新
- **Given**: 远程题库有新版本，包含50道新增题目
- **When**: 触发题库更新
- **Then**: 仅下载新增的50道题目，本地已有题目不重复下载
- **Verification**: `programmatic`

### AC-4: 版本管理
- **Given**: 题库更新多次
- **When**: 查询题库版本信息
- **Then**: 返回当前版本号和更新历史
- **Verification**: `programmatic`

### AC-5: 离线支持
- **Given**: 用户设备无网络连接
- **When**: 启动应用并浏览题库
- **Then**: 正常显示本地缓存的题目数据
- **Verification**: `human-judgment`

### AC-6: 向后兼容
- **Given**: 现有用户进度数据（`progress.json`）
- **When**: 升级到动态题库系统
- **Then**: 用户进度数据正常加载，原有答题记录不丢失
- **Verification**: `programmatic`

## Open Questions

- [ ] 是否需要支持付费题库API？如果需要，如何处理API密钥的安全存储？
- [ ] 题目数据的版本号是否需要与用户进度数据关联？
- [ ] 是否需要支持题库数据的增量同步（删除已删除的题目）？
- [ ] 远程API的具体接口规范是什么？是否需要设计一套标准API规范？
- [ ] 是否需要支持题目数据的加密存储？

## 附录：标准题目数据格式

```json
{
    "id": 1,
    "subject": "民法",
    "chapter": "民法总则",
    "type": "单选",
    "question": "题目内容",
    "options": [
        {"label": "A", "text": "选项A内容"},
        {"label": "B", "text": "选项B内容"}
    ],
    "answer": "A",
    "explanation": "答案解析",
    "difficulty": 2,
    "knowledge_point": "知识点名称",
    "source": "本地题库",
    "version": "1.0",
    "updated_at": "2024-01-01 12:00:00"
}
```

**字段说明**:
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| id | int | 是 | 题目唯一标识 |
| subject | str | 是 | 科目名称 |
| chapter | str | 否 | 章节名称 |
| type | str | 是 | 题型（单选/多选/不定项/判断） |
| question | str | 是 | 题目内容 |
| options | list | 是 | 选项列表 |
| answer | str | 是 | 正确答案（如"A"或"AB"） |
| explanation | str | 是 | 答案解析 |
| difficulty | int | 否 | 难度级别（1-5） |
| knowledge_point | str | 否 | 关联知识点 |
| source | str | 否 | 数据源标识 |
| version | str | 否 | 数据版本号 |
| updated_at | str | 否 | 更新时间 |
