# 接口自动化测试平台

一个使用 Flask + HTML 开发的接口自动化测试平台，支持环境配置、项目管理、接口管理、用例管理、测试执行和报告生成等功能。

## 功能特性

- **环境管理**：支持配置不同的测试环境（测试、预发布、生产等）
- **项目管理**：按项目组织接口和用例
- **接口管理**：定义和管理API接口信息
- **用例管理**：创建单接口用例和场景用例
- **测试执行**：
  - 单接口用例执行
  - 场景用例执行（多个接口按顺序执行）
  - 批量用例执行
- **报告生成**：生成详细的测试报告和统计信息
- **数据存储**：使用SQLite数据库存储所有信息

## 技术栈

- 后端：Python Flask
- 前端：HTML/CSS/JavaScript
- 数据库：SQLite

## 快速开始

1. 确保系统已安装Python 3.x
2. 安装依赖：
   ```bash
   pip install flask requests
   ```
3. 启动服务：
   ```bash
   python backend.py
   ```
4. 访问平台：
   打开浏览器访问 `http://localhost:5000`

## 使用说明

### 1. 环境配置
- 进入"环境管理"页面
- 添加测试环境（如测试服务器地址、请求头等）

### 2. 项目管理
- 进入"项目管理"页面
- 创建项目来组织接口和用例

### 3. 接口管理
- 选择项目，添加需要测试的API接口
- 配置接口的URL、方法、请求头等信息

### 4. 用例管理
- 为接口创建测试用例
- 配置请求参数、请求体、预期结果等
- 支持创建场景用例（将多个接口用例组合成业务场景）

### 5. 测试执行
- 选择环境和用例进行执行
- 支持单个执行、批量执行
- 查看执行结果

### 6. 报告查看
- 在"测试报告"页面查看历史执行记录
- 查看通过率统计等

## 数据库结构

平台使用SQLite数据库，包含以下表：

- `environments`: 环境配置表
- `projects`: 项目表
- `interfaces`: 接口表
- `test_cases`: 用例表（含场景用例）
- `test_records`: 测试记录表

## API接口

- `GET /api/environments`: 获取环境列表
- `POST /api/environments`: 添加环境
- `GET /api/projects`: 获取项目列表
- `POST /api/projects`: 添加项目
- `GET /api/interfaces`: 获取接口列表
- `POST /api/interfaces`: 添加接口
- `GET /api/test_cases`: 获取用例列表
- `POST /api/test_cases`: 添加用例
- `POST /api/execute_test`: 执行测试
- `POST /api/execute_batch`: 批量执行测试
- `GET /api/test_report`: 获取测试报告
- `GET /api/test_records`: 获取测试记录

## 文件结构

- `backend.py`: Flask后端代码
- `frontend.html`: 前端页面代码
- `test_platform.db`: SQLite数据库文件（自动生成）

## 扩展功能

平台设计具有良好的扩展性，可以按需添加以下功能：

- 更丰富的断言机制
- 测试数据管理
- 定时任务执行
- 邮件通知
- 更多的报告格式（HTML、PDF等）
- 测试用例导入导出