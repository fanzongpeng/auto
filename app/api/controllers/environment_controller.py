"""
环境管理控制器
处理环境相关的API请求
"""

from flask import request, jsonify
from app.models.database import EnvironmentModel
from app.utils.logger import api_logger


def get_environments():
    """获取环境列表"""
    project_id = request.args.get('project_id', type=int)
    page = request.args.get('page', 1, type=int)
    page_size = request.args.get('page_size', 10, type=int)
    
    api_logger.debug(f"获取环境配置，项目ID: {project_id}, 页码: {page}, 每页数量: {page_size}")
    try:
        environments = EnvironmentModel.get_all(project_id, page, page_size)
        total_count = EnvironmentModel.get_total_count(project_id)
        
        # 计算总页数
        total_pages = (total_count + page_size - 1) // page_size
        
        result = {
            'data': environments,
            'pagination': {
                'current_page': page,
                'page_size': page_size,
                'total_count': total_count,
                'total_pages': total_pages
            }
        }
        
        api_logger.info(f"返回 {len(environments)} 个环境配置，共 {total_count} 条")
        return jsonify(result)
    except Exception as e:
        api_logger.error(f"获取环境配置时发生错误: {str(e)}")
        return jsonify({'error': str(e)}), 500


def create_environment():
    """创建环境"""
    data = request.get_json()
    if not data:
        return jsonify({'error': '请求体为空'}), 400
    
    api_logger.info(f"创建环境配置: {data.get('name', 'Unknown')}, 项目ID: {data.get('project_id')}")
    try:
        env_id = EnvironmentModel.create(data)
        api_logger.info(f"环境配置创建成功，ID: {env_id}")
        return jsonify({'id': env_id, 'message': '环境创建成功'})
    except Exception as e:
        api_logger.error(f"创建环境配置时发生错误: {str(e)}")
        return jsonify({'error': str(e)}), 500


def update_environment(env_id):
    """更新环境"""
    data = request.get_json()
    success = EnvironmentModel.update(env_id, data)
    if success:
        return jsonify({'message': '环境更新成功'})
    else:
        return jsonify({'error': '环境不存在'}), 404


def delete_environment(env_id):
    """删除环境"""
    success = EnvironmentModel.delete(env_id)
    if success:
        return jsonify({'message': '环境删除成功'})
    else:
        return jsonify({'error': '环境不存在'}), 404