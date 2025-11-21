"""
项目管理控制器
处理项目相关的API请求
"""

from flask import request, jsonify
from app.models.database import ProjectModel
from app.utils.logger import api_logger
import pytz
from datetime import datetime


def get_projects():
    """获取项目列表"""
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    
    projects = ProjectModel.get_all(page, page_size)
    total_count = ProjectModel.get_total_count()
    
    # 计算总页数
    total_pages = (total_count + page_size - 1) // page_size
    
    # 处理时间戳时区问题，将UTC时间转换为本地时间
    beijing_tz = pytz.timezone('Asia/Shanghai')
    for project in projects:
        if project.get('created_at'):
            try:
                # 解析时间字符串
                utc_time = datetime.fromisoformat(project['created_at'].replace('Z', '+00:00'))
                # 如果时间是naive datetime，假设它是UTC
                if utc_time.tzinfo is None:
                    utc_time = pytz.utc.localize(utc_time)
                # 转换为北京时间
                local_time = utc_time.astimezone(beijing_tz)
                # 格式化为字符串返回
                project['created_at'] = local_time.strftime('%Y-%m-%d %H:%M:%S')
            except:
                # 如果解析失败，保持原始值
                pass
    
    result = {
        'data': projects,
        'pagination': {
            'current_page': page,
            'page_size': page_size,
            'total_count': total_count,
            'total_pages': total_pages
        }
    }
    
    return jsonify(result)


def create_project():
    """创建项目"""
    data = request.get_json()
    proj_id = ProjectModel.create(data)
    return jsonify({'id': proj_id, 'message': '项目创建成功'})


def update_project(proj_id):
    """更新项目"""
    data = request.get_json()
    success = ProjectModel.update(proj_id, data)
    if success:
        return jsonify({'message': '项目更新成功'})
    else:
        return jsonify({'error': '项目不存在'}), 404


def delete_project(proj_id):
    """删除项目"""
    success = ProjectModel.delete(proj_id)
    if success:
        return jsonify({'message': '项目删除成功'})
    else:
        return jsonify({'error': '项目不存在'}), 404