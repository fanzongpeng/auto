"""
API路由模块
定义了所有API端点的处理函数
"""

from flask import Blueprint, request, jsonify
from app.models.database import (
    EnvironmentModel, ProjectModel, InterfaceModel, 
    TestCaseModel, TestRecordModel, TestDataModel,
    ScheduledTaskModel, EmailConfigModel, EmailNotificationModel
)
from app.utils.test_executor import execute_single_test_case, execute_scene_test_case, execute_batch_test_cases, execute_scene_test_case_with_params
from app.utils.report_generator import generate_test_report, generate_html_report, generate_pdf_report
from app.utils.email_sender import send_email_notification, check_and_send_notifications
from app.utils.data_importer import import_testcases
from app.utils.logger import api_logger
from app.api.controllers.environment_controller import get_environments, create_environment, update_environment, delete_environment
from app.api.controllers.project_controller import get_projects, create_project, update_project, delete_project
from app.api.controllers.interface_controller import get_interfaces, create_interface, update_interface, delete_interface
from app.api.controllers.testcase_controller import get_test_cases, create_test_case, update_test_case, delete_test_case, execute_scene_test
from app.api.controllers.execution_controller import execute_test as exec_test, execute_batch as exec_batch
from typing import Dict, Any
import json
import pytz
from datetime import datetime

# 创建API蓝图
api_bp = Blueprint('api', __name__)


# 环境相关API
@api_bp.route('/api/environments', methods=['GET', 'POST'])
def environments():
    """环境配置API"""
    api_logger.info("环境配置API被调用")
    if request.method == 'GET':
        return get_environments()
    elif request.method == 'POST':
        return create_environment()


@api_bp.route('/api/environments/<int:env_id>', methods=['PUT', 'DELETE'])
def environment_detail(env_id):
    """环境配置详情API"""
    if request.method == 'PUT':
        return update_environment(env_id)
    elif request.method == 'DELETE':
        return delete_environment(env_id)


# 项目相关API
@api_bp.route('/api/projects', methods=['GET', 'POST'])
def projects():
    """项目管理API"""
    if request.method == 'GET':
        return get_projects()
    elif request.method == 'POST':
        return create_project()


@api_bp.route('/api/projects/<int:proj_id>', methods=['PUT', 'DELETE'])
def project_detail(proj_id):
    """项目详情API"""
    if request.method == 'PUT':
        return update_project(proj_id)
    elif request.method == 'DELETE':
        return delete_project(proj_id)


# 接口相关API
@api_bp.route('/api/interfaces', methods=['GET', 'POST'])
def interfaces():
    """接口管理API"""
    if request.method == 'GET':
        return get_interfaces()
    elif request.method == 'POST':
        return create_interface()


@api_bp.route('/api/interfaces/<int:iface_id>', methods=['PUT', 'DELETE'])
def interface_detail(iface_id):
    """接口详情API"""
    if request.method == 'PUT':
        return update_interface(iface_id)
    elif request.method == 'DELETE':
        return delete_interface(iface_id)


# 测试用例相关API
@api_bp.route('/api/test_cases', methods=['GET', 'POST'])
def test_cases():
    """测试用例管理API"""
    if request.method == 'GET':
        interface_id = request.args.get('interface_id', type=int)
        project_id = request.args.get('project_id', type=int)
        if project_id:
            # 根据项目ID获取用例
            test_cases = TestCaseModel.get_by_project_id(project_id)
            # 处理时间戳时区问题，将UTC时间转换为本地时间
            beijing_tz = pytz.timezone('Asia/Shanghai')
            for case in test_cases:
                # 如果是场景用例，获取步骤信息
                if case.get('is_scene') and case.get('scene_steps'):
                    try:
                        scene_steps = json.loads(case['scene_steps'])
                        for step in scene_steps:
                            # 获取步骤中用例的详细信息
                            if 'case_id' in step:
                                step_case = TestCaseModel.get_by_id(step['case_id'])
                                if step_case:
                                    step['case_name'] = step_case.get('name', f'用例 {step["case_id"]}')
                                    # 获取关联的接口和项目信息
                                    if step_case.get('interface_id'):
                                        interface = InterfaceModel.get_by_id(step_case['interface_id'])
                                        if interface:
                                            step['interface_name'] = interface.get('name', f'接口 {step_case["interface_id"]}')
                                            step['project_id'] = interface.get('project_id')  # 添加项目ID信息
                    except:
                        pass  # 如果解析失败，保持原有数据不变
        elif interface_id:
            test_cases = TestCaseModel.get_all(interface_id)
        else:
            test_cases = TestCaseModel.get_all()
        return jsonify(test_cases)
    
    elif request.method == 'POST':
        data = request.get_json()
        case_id = TestCaseModel.create(data)
        return jsonify({'id': case_id, 'message': '用例创建成功'})


@api_bp.route('/api/test_cases/<int:case_id>', methods=['PUT', 'DELETE'])
def test_case_detail(case_id):
    """测试用例详情API"""
    if request.method == 'PUT':
        data = request.get_json()
        success = TestCaseModel.update(case_id, data)
        if success:
            return jsonify({'message': '用例更新成功'})
        else:
            return jsonify({'error': '用例不存在'}), 404
    
    elif request.method == 'DELETE':
        success = TestCaseModel.delete(case_id)
        if success:
            return jsonify({'message': '用例删除成功'})
        else:
            return jsonify({'error': '用例不存在'}), 404


# 执行场景用例的API端点
@api_bp.route('/api/execute_scene_test', methods=['POST'])
def execute_scene_test():
    """执行场景用例，支持参数提取和替换"""
    from app.utils.test_executor import execute_scene_test_case_with_params
    data = request.get_json()
    case_id = data['case_id']
    env_id = data.get('env_id', 1)  # 默认环境
    
    test_case = TestCaseModel.get_by_id(case_id)
    if not test_case:
        return jsonify({'status': 'FAIL', 'message': '用例不存在'})
    
    if not test_case['is_scene']:
        return jsonify({'status': 'FAIL', 'message': '不是场景用例'})
    
    # 执行场景用例
    result = execute_scene_test_case_with_params(case_id, env_id)
    
    # 检查是否需要发送邮件通知
    if result['status'] == 'FAIL':
        event_data = {
            'case_id': case_id,
            'case_name': test_case['name'],
            'status': 'FAIL',
            'message': result.get('message', ''),
            'assertion_details': result.get('assertion_details', [])
        }
        check_and_send_notifications('test_failure', event_data)
    elif result['status'] == 'PASS':
        event_data = {
            'case_id': case_id,
            'case_name': test_case['name'],
            'status': 'PASS'
        }
        check_and_send_notifications('test_success', event_data)
    
    return jsonify(result)


# 测试执行相关API
@api_bp.route('/api/execute_test', methods=['POST'])
def execute_test():
    """执行单个测试用例"""
    data = request.get_json()
    case_id = data['case_id']
    env_id = data.get('env_id', 1)  # 默认环境
    
    test_case = TestCaseModel.get_by_id(case_id)
    if not test_case:
        return jsonify({'status': 'FAIL', 'message': '用例不存在'})
    
    if test_case['is_scene']:
        result = execute_scene_test_case(case_id, env_id)
    else:
        result = execute_single_test_case(case_id, env_id)
    
    # 检查是否需要发送邮件通知
    if result['status'] == 'FAIL':
        event_data = {
            'case_id': case_id,
            'case_name': test_case['name'],
            'status': 'FAIL',
            'message': result.get('message', ''),
            'assertion_details': result.get('assertion_details', [])
        }
        check_and_send_notifications('test_failure', event_data)
    elif result['status'] == 'PASS':
        event_data = {
            'case_id': case_id,
            'case_name': test_case['name'],
            'status': 'PASS'
        }
        check_and_send_notifications('test_success', event_data)
    
    return jsonify(result)


@api_bp.route('/api/execute_batch', methods=['POST'])
def execute_batch():
    """批量执行测试用例"""
    data = request.get_json()
    case_ids = data['case_ids']
    env_id = data.get('env_id', 1)  # 默认环境
    
    results = []
    for case_id in case_ids:
        test_case = TestCaseModel.get_by_id(case_id)
        if not test_case:
            results.append({'case_id': case_id, 'status': 'FAIL', 'message': '用例不存在'})
            continue
        
        if test_case['is_scene']:
            result = execute_scene_test_case(case_id, env_id)
        else:
            result = execute_single_test_case(case_id, env_id)
        
        results.append({'case_id': case_id, 'result': result})
    
    return jsonify({'results': results})


# 测试记录相关API
@api_bp.route('/api/test_records', methods=['GET'])
def test_records():
    """测试记录管理API"""
    case_id = request.args.get('case_id', type=int)
    records = TestRecordModel.get_all(case_id)
    # 处理时间戳时区问题，将UTC时间转换为本地时间
    beijing_tz = pytz.timezone('Asia/Shanghai')
    for record in records:
        if record.get('execution_time'):
            try:
                # 解析时间字符串
                utc_time = datetime.fromisoformat(record['execution_time'].replace('Z', '+00:00'))
                # 如果时间是naive datetime，假设它是UTC
                if utc_time.tzinfo is None:
                    utc_time = pytz.utc.localize(utc_time)
                # 转换为北京时间
                local_time = utc_time.astimezone(beijing_tz)
                # 格式化为字符串返回
                record['execution_time'] = local_time.strftime('%Y-%m-%d %H:%M:%S')
            except:
                # 如果解析失败，保持原始值
                pass
    return jsonify(records)


@api_bp.route('/api/test_records/<int:record_id>', methods=['GET'])
def test_record_detail(record_id):
    """测试记录详情API"""
    record = TestRecordModel.get_by_id(record_id)
    if record:
        # 处理时间戳时区问题，将UTC时间转换为本地时间
        beijing_tz = pytz.timezone('Asia/Shanghai')
        if record.get('execution_time'):
            try:
                # 解析时间字符串
                utc_time = datetime.fromisoformat(record['execution_time'].replace('Z', '+00:00'))
                # 如果时间是naive datetime，假设它是UTC
                if utc_time.tzinfo is None:
                    utc_time = pytz.utc.localize(utc_time)
                # 转换为北京时间
                local_time = utc_time.astimezone(beijing_tz)
                # 格式化为字符串返回
                record['execution_time'] = local_time.strftime('%Y-%m-%d %H:%M:%S')
            except:
                # 如果解析失败，保持原始值
                pass
        return jsonify(record)
    else:
        return jsonify({'error': '记录不存在'}), 404


# 测试数据相关API
@api_bp.route('/api/test_data', methods=['GET', 'POST'])
def test_data():
    """测试数据管理API"""
    if request.method == 'GET':
        data_type = request.args.get('type')  # global, project, interface, case
        scope_id = request.args.get('scope_id', type=int)
        
        data = TestDataModel.get_all(data_type, scope_id)
        # 处理时间戳时区问题，将UTC时间转换为本地时间
        beijing_tz = pytz.timezone('Asia/Shanghai')
        for item in data:
            if item.get('created_at'):
                try:
                    # 解析时间字符串
                    utc_time = datetime.fromisoformat(item['created_at'].replace('Z', '+00:00'))
                    # 如果时间是naive datetime，假设它是UTC
                    if utc_time.tzinfo is None:
                        utc_time = pytz.utc.localize(utc_time)
                    # 转换为北京时间
                    local_time = utc_time.astimezone(beijing_tz)
                    # 格式化为字符串返回
                    item['created_at'] = local_time.strftime('%Y-%m-%d %H:%M:%S')
                except:
                    # 如果解析失败，保持原始值
                    pass
        return jsonify(data)
    
    elif request.method == 'POST':
        data = request.get_json()
        data_id = TestDataModel.create(data)
        return jsonify({'id': data_id, 'message': '测试数据创建成功'})


@api_bp.route('/api/test_data/<int:data_id>', methods=['PUT', 'DELETE'])
def test_data_detail(data_id):
    """测试数据详情API"""
    if request.method == 'PUT':
        data = request.get_json()
        success = TestDataModel.update(data_id, data)
        if success:
            return jsonify({'message': '测试数据更新成功'})
        else:
            return jsonify({'error': '测试数据不存在'}), 404
    
    elif request.method == 'DELETE':
        success = TestDataModel.delete(data_id)
        if success:
            return jsonify({'message': '测试数据删除成功'})
        else:
            return jsonify({'error': '测试数据不存在'}), 404


# 邮箱配置相关API
@api_bp.route('/api/email_configs', methods=['GET', 'POST'])
def email_configs():
    """邮箱配置管理API"""
    if request.method == 'GET':
        configs = EmailConfigModel.get_all()
        # 处理时间戳时区问题，将UTC时间转换为本地时间
        beijing_tz = pytz.timezone('Asia/Shanghai')
        for config in configs:
            if config.get('created_at'):
                try:
                    # 解析时间字符串
                    utc_time = datetime.fromisoformat(config['created_at'].replace('Z', '+00:00'))
                    # 如果时间是naive datetime，假设它是UTC
                    if utc_time.tzinfo is None:
                        utc_time = pytz.utc.localize(utc_time)
                    # 转换为北京时间
                    local_time = utc_time.astimezone(beijing_tz)
                    # 格式化为字符串返回
                    config['created_at'] = local_time.strftime('%Y-%m-%d %H:%M:%S')
                except:
                    # 如果解析失败，保持原始值
                    pass
        return jsonify(configs)
    
    elif request.method == 'POST':
        data = request.get_json()
        config_id = EmailConfigModel.create(data)
        return jsonify({'id': config_id, 'message': '邮箱配置创建成功'})


@api_bp.route('/api/email_configs/<int:config_id>', methods=['PUT', 'DELETE'])
def email_config_detail(config_id):
    """邮箱配置详情API"""
    if request.method == 'PUT':
        data = request.get_json()
        success = EmailConfigModel.update(config_id, data)
        if success:
            return jsonify({'message': '邮箱配置更新成功'})
        else:
            return jsonify({'error': '邮箱配置不存在'}), 404
    
    elif request.method == 'DELETE':
        success = EmailConfigModel.delete(config_id)
        if success:
            return jsonify({'message': '邮箱配置删除成功'})
        else:
            return jsonify({'error': '邮箱配置不存在'}), 404


# 邮件通知规则相关API
@api_bp.route('/api/email_notifications', methods=['GET', 'POST'])
def email_notifications():
    """邮件通知规则管理API"""
    if request.method == 'GET':
        notifications = EmailNotificationModel.get_all()
        # 处理时间戳时区问题，将UTC时间转换为本地时间
        beijing_tz = pytz.timezone('Asia/Shanghai')
        for notification in notifications:
            if notification.get('created_at'):
                try:
                    # 解析时间字符串
                    utc_time = datetime.fromisoformat(notification['created_at'].replace('Z', '+00:00'))
                    # 如果时间是naive datetime，假设它是UTC
                    if utc_time.tzinfo is None:
                        utc_time = pytz.utc.localize(utc_time)
                    # 转换为北京时间
                    local_time = utc_time.astimezone(beijing_tz)
                    # 格式化为字符串返回
                    notification['created_at'] = local_time.strftime('%Y-%m-%d %H:%M:%S')
                except:
                    # 如果解析失败，保持原始值
                    pass
        return jsonify(notifications)
    
    elif request.method == 'POST':
        data = request.get_json()
        notification_id = EmailNotificationModel.create(data)
        return jsonify({'id': notification_id, 'message': '邮件通知规则创建成功'})


@api_bp.route('/api/email_notifications/<int:notification_id>', methods=['PUT', 'DELETE'])
def email_notification_detail(notification_id):
    """邮件通知规则详情API"""
    if request.method == 'PUT':
        data = request.get_json()
        success = EmailNotificationModel.update(notification_id, data)
        if success:
            return jsonify({'message': '邮件通知规则更新成功'})
        else:
            return jsonify({'error': '邮件通知规则不存在'}), 404
    
    elif request.method == 'DELETE':
        success = EmailNotificationModel.delete(notification_id)
        if success:
            return jsonify({'message': '邮件通知规则删除成功'})
        else:
            return jsonify({'error': '邮件通知规则不存在'}), 404


# 定时任务相关API
@api_bp.route('/api/scheduled_tasks', methods=['GET', 'POST'])
def scheduled_tasks():
    """定时任务管理API"""
    if request.method == 'GET':
        tasks = ScheduledTaskModel.get_all()
        # 处理时间戳时区问题，将UTC时间转换为本地时间
        beijing_tz = pytz.timezone('Asia/Shanghai')
        for task in tasks:
            if task.get('created_at'):
                try:
                    # 解析时间字符串
                    utc_time = datetime.fromisoformat(task['created_at'].replace('Z', '+00:00'))
                    # 如果时间是naive datetime，假设它是UTC
                    if utc_time.tzinfo is None:
                        utc_time = pytz.utc.localize(utc_time)
                    # 转换为北京时间
                    local_time = utc_time.astimezone(beijing_tz)
                    # 格式化为字符串返回
                    task['created_at'] = local_time.strftime('%Y-%m-%d %H:%M:%S')
                except:
                    # 如果解析失败，保持原始值
                    pass
            if task.get('last_run'):
                try:
                    # 解析时间字符串
                    utc_time = datetime.fromisoformat(task['last_run'].replace('Z', '+00:00'))
                    # 如果时间是naive datetime，假设它是UTC
                    if utc_time.tzinfo is None:
                        utc_time = pytz.utc.localize(utc_time)
                    # 转换为北京时间
                    local_time = utc_time.astimezone(beijing_tz)
                    # 格式化为字符串返回
                    task['last_run'] = local_time.strftime('%Y-%m-%d %H:%M:%S')
                except:
                    # 如果解析失败，保持原始值
                    pass
            if task.get('next_run'):
                try:
                    # 解析时间字符串
                    utc_time = datetime.fromisoformat(task['next_run'].replace('Z', '+00:00'))
                    # 如果时间是naive datetime，假设它是UTC
                    if utc_time.tzinfo is None:
                        utc_time = pytz.utc.localize(utc_time)
                    # 转换为北京时间
                    local_time = utc_time.astimezone(beijing_tz)
                    # 格式化为字符串返回
                    task['next_run'] = local_time.strftime('%Y-%m-%d %H:%M:%S')
                except:
                    # 如果解析失败，保持原始值
                    pass
        return jsonify(tasks)
    
    elif request.method == 'POST':
        data = request.get_json()
        
        # 验证cron表达式
        try:
            from apscheduler.triggers.cron import CronTrigger
            CronTrigger.from_crontab(data['cron_expression'])
        except:
            return jsonify({'error': '无效的Cron表达式'}), 400
        
        task_id = ScheduledTaskModel.create(data)
        return jsonify({'id': task_id, 'message': '定时任务创建成功'})


@api_bp.route('/api/scheduled_tasks/<int:task_id>', methods=['PUT', 'DELETE'])
def scheduled_task_detail(task_id):
    """定时任务详情API"""
    if request.method == 'PUT':
        data = request.get_json()
        
        # 验证cron表达式
        try:
            from apscheduler.triggers.cron import CronTrigger
            CronTrigger.from_crontab(data['cron_expression'])
        except:
            return jsonify({'error': '无效的Cron表达式'}), 400
        
        success = ScheduledTaskModel.update(task_id, data)
        if success:
            return jsonify({'message': '定时任务更新成功'})
        else:
            return jsonify({'error': '定时任务不存在'}), 404
    
    elif request.method == 'DELETE':
        success = ScheduledTaskModel.delete(task_id)
        if success:
            return jsonify({'message': '定时任务删除成功'})
        else:
            return jsonify({'error': '定时任务不存在'}), 404


# 测试报告相关API
@api_bp.route('/api/test_report', methods=['GET'])
def test_report():
    """获取测试报告"""
    case_id = request.args.get('case_id', type=int)
    report = generate_test_report(case_id)
    return jsonify(report)


@api_bp.route('/api/report/html', methods=['GET'])
def get_html_report():
    """获取HTML格式报告"""
    case_id = request.args.get('case_id', type=int)
    html_content = generate_html_report(case_id)
    return html_content, 200, {'Content-Type': 'text/html; charset=utf-8'}


@api_bp.route('/api/report/pdf_data', methods=['GET'])
def get_pdf_report_data():
    """获取PDF格式报告数据"""
    case_id = request.args.get('case_id', type=int)
    pdf_html = generate_pdf_report(case_id)
    return pdf_html, 200, {'Content-Type': 'text/html; charset=utf-8'}


# 用例导入导出相关API
@api_bp.route('/api/export_testcases', methods=['GET'])
def export_testcases():
    """导出测试用例"""
    from datetime import datetime
    from app.models.database import DatabaseManager
    
    project_id = request.args.get('project_id', type=int)
    
    db = DatabaseManager()
    conn = db.get_connection()
    
    try:
        # 如果指定了项目ID，则导出该项目下的所有用例
        if project_id:
            # 获取项目信息
            project = conn.execute("SELECT * FROM projects WHERE id=?", (project_id,)).fetchone()
            if not project:
                return jsonify({'error': '项目不存在'}), 404
            
            # 获取该项目下的所有接口
            interfaces = conn.execute("SELECT * FROM interfaces WHERE project_id=?", (project_id,)).fetchall()
            
            # 获取该项目下的所有用例
            test_cases = conn.execute("""
                SELECT tc.*, i.name as interface_name, i.url as interface_url, i.method as interface_method
                FROM test_cases tc
                LEFT JOIN interfaces i ON tc.interface_id = i.id
                WHERE i.project_id=?
            """, (project_id,)).fetchall()
        else:
            # 导出所有用例
            interfaces = conn.execute("SELECT * FROM interfaces").fetchall()
            test_cases = conn.execute("""
                SELECT tc.*, i.name as interface_name, i.url as interface_url, i.method as interface_method
                FROM test_cases tc
                LEFT JOIN interfaces i ON tc.interface_id = i.id
            """).fetchall()
    finally:
        conn.close()
    
    # 构建导出数据
    export_data = {
        'export_time': datetime.now().isoformat(),
        'project': dict(project) if project_id and project else None,
        'interfaces': [dict(iface) for iface in interfaces],
        'test_cases': [dict(case) for case in test_cases]
    }
    
    return jsonify(export_data)


@api_bp.route('/api/import_testcases', methods=['POST'])
def import_testcases_api():
    """导入测试用例"""
    if 'file' not in request.files:
        return jsonify({'error': '没有上传文件'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': '没有选择文件'}), 400
    
    try:
        # 读取并解析JSON文件
        content = file.read().decode('utf-8')
        import_data = json.loads(content)
        
        result = import_testcases(import_data)
        return jsonify(result)
    except json.JSONDecodeError:
        return jsonify({'error': 'JSON文件格式错误'}), 400
    except Exception as e:
        return jsonify({'error': f'导入失败: {str(e)}'}), 500