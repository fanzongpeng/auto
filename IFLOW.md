# 接口自动化测试平台

## 项目概述

这是一个使用 Flask + HTML 开发的接口自动化测试平台，支持环境配置、项目管理、接口管理、用例管理、测试执行和报告生成等功能。该平台旨在提供一个高效、可靠的接口测试解决方案，让测试人员可以轻松地创建、管理和执行接口测试用例。

## 技术栈

- 后端：Python Flask
- 前端：HTML/CSS/JavaScript
- 数据库：SQLite
- 定时任务：APScheduler
- HTTP请求：requests
- 邮件发送：smtplib

## 功能特性

### 1. 环境管理
- 支持配置不同的测试环境（测试、预发布、生产等）
- 可配置基础URL、请求头等环境相关参数

### 2. 项目管理
- 按项目组织接口和用例
- 支持创建、编辑、删除项目

### 3. 接口管理
- 定义和管理API接口信息
- 配置接口的URL、方法、请求头等信息

### 4. 用例管理
- 创建单接口用例和场景用例
- 配置请求参数、请求体、预期结果等
- 支持创建场景用例（将多个接口用例组合成业务场景）

### 5. 测试数据管理
- 支持全局、项目、接口、用例级别的测试数据
- 数据以JSON格式存储，便于复用

### 6. 测试执行
- 单接口用例执行
- 场景用例执行（多个接口按顺序执行）
- 批量用例执行
- 实时查看执行结果

### 7. 报告生成
- 生成详细的测试报告和统计信息
- 支持JSON、HTML、PDF格式的报告导出
- 提供测试记录查看功能

### 8. 邮件通知
- 支持配置邮箱信息（SMTP服务器、端口、认证信息）
- 可设置通知规则（测试失败、测试成功、定时任务执行、每日报告）
- 支持自定义邮件主题和内容模板

### 9. 定时任务
- 支持Cron表达式的定时任务配置
- 可设置单个用例、批量用例或场景用例的定时执行
- 任务状态管理（激活/非激活）

### 10. 导入导出功能
- 支持测试用例的JSON格式导入和导出
- 便于团队间用例共享和备份

## 数据库结构

平台使用SQLite数据库，包含以下表：

- `environments`: 环境配置表
- `projects`: 项目表
- `interfaces`: 接口表
- `test_cases`: 用例表（含场景用例）
- `test_records`: 测试记录表
- `scheduled_tasks`: 定时任务表
- `email_configs`: 邮箱配置表
- `email_notifications`: 邮件通知规则表
- `test_data`: 测试数据表

## API接口

### 环境管理API
- `GET /api/environments`: 获取环境列表
- `POST /api/environments`: 添加环境
- `PUT /api/environments/<int:env_id>`: 更新环境
- `DELETE /api/environments/<int:env_id>`: 删除环境

### 项目管理API
- `GET /api/projects`: 获取项目列表
- `POST /api/projects`: 添加项目
- `PUT /api/projects/<int:proj_id>`: 更新项目
- `DELETE /api/projects/<int:proj_id>`: 删除项目

### 接口管理API
- `GET /api/interfaces`: 获取接口列表
- `POST /api/interfaces`: 添加接口
- `PUT /api/interfaces/<int:iface_id>`: 更新接口
- `DELETE /api/interfaces/<int:iface_id>`: 删除接口

### 用例管理API
- `GET /api/test_cases`: 获取用例列表
- `POST /api/test_cases`: 添加用例
- `PUT /api/test_cases/<int:case_id>`: 更新用例
- `DELETE /api/test_cases/<int:case_id>`: 删除用例

### 测试执行API
- `POST /api/execute_test`: 执行单个测试
- `POST /api/execute_batch`: 批量执行测试

### 测试报告API
- `GET /api/test_report`: 获取测试报告
- `GET /api/test_records`: 获取测试记录
- `GET /api/test_records/<int:record_id>`: 获取特定测试记录
- `GET /api/report/html`: 生成HTML格式报告
- `GET /api/report/pdf_data`: 生成PDF数据

### 测试数据API
- `GET /api/test_data`: 获取测试数据列表
- `POST /api/test_data`: 添加测试数据
- `PUT /api/test_data/<int:data_id>`: 更新测试数据
- `DELETE /api/test_data/<int:data_id>`: 删除测试数据

### 邮件配置API
- `GET /api/email_configs`: 获取邮箱配置列表
- `POST /api/email_configs`: 添加邮箱配置
- `PUT /api/email_configs/<int:config_id>`: 更新邮箱配置
- `DELETE /api/email_configs/<int:config_id>`: 删除邮箱配置

### 邮件通知API
- `GET /api/email_notifications`: 获取邮件通知规则列表
- `POST /api/email_notifications`: 添加邮件通知规则
- `PUT /api/email_notifications/<int:notification_id>`: 更新邮件通知规则
- `DELETE /api/email_notifications/<int:notification_id>`: 删除邮件通知规则

### 定时任务API
- `GET /api/scheduled_tasks`: 获取定时任务列表
- `POST /api/scheduled_tasks`: 添加定时任务
- `PUT /api/scheduled_tasks/<int:task_id>`: 更新定时任务
- `DELETE /api/scheduled_tasks/<int:task_id>`: 删除定时任务

### 导入导出API
- `GET /api/export_testcases`: 导出测试用例
- `POST /api/import_testcases`: 导入测试用例

## 前端功能

前端采用单页应用设计，包含以下功能模块标签页：

1. 环境管理：配置和管理测试环境
2. 项目管理：创建和管理测试项目
3. 接口管理：定义和管理API接口
4. 用例管理：创建和管理测试用例
5. 数据管理：管理全局和局部测试数据
6. 邮件设置：配置邮箱和通知规则
7. 定时任务：设置和管理定时执行任务
8. 测试执行：手动执行测试并查看结果
9. 测试报告：查看历史测试记录和报告

## 断言机制

平台提供了多样化的断言机制：
- 状态码断言
- 响应头断言
- 响应体内容断言
- JSON路径断言（支持通过路径访问嵌套JSON数据）
- 响应时间断言（验证接口是否在指定时间内返回）

## 扩展功能

平台设计具有良好的扩展性，可以按需添加以下功能：

- 更丰富的断言机制
- 测试数据管理（已实现）
- 定时任务执行（已实现）
- 邮件通知（已实现）
- 更多的报告格式（HTML、PDF等）（已实现）
- 测试用例导入导出（已实现）
- 更复杂的场景用例管理
- 用户权限管理
- API文档集成

## 启动和运行

1. 确保系统已安装Python 3.x
2. 安装依赖：
   ```bash
   pip install flask requests apscheduler
   ```
3. 启动服务：
   ```bash
   python backend.py
   ```
4. 访问平台：
   打开浏览器访问 `http://localhost:5000`

## 开发约定

- 后端使用Flask框架处理HTTP请求和数据库操作
- 前端使用原生JavaScript实现交互逻辑
- 数据库使用SQLite，通过SQL语句直接操作
- API返回JSON格式数据
- 代码采用函数式组织，主要功能模块化实现
- 使用CORS友好的API设计，便于前端调用