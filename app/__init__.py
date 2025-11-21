"""
接口自动化测试平台主应用
Flask应用工厂模式实现
"""

from flask import Flask, render_template
from app.api.routes import api_bp
from app.models.database import DatabaseManager
from app.utils.logger import setup_logging, app_logger
from config import config
import os
import time
from datetime import datetime
import pytz


def create_app(config_name=None):
    """
    创建Flask应用实例
    
    Args:
        config_name: 配置名称 ('development', 'production', 'testing')
        
    Returns:
        Flask: Flask应用实例
    """
    # 确定配置
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')
    
    # 创建Flask应用
    app = Flask(__name__, 
                template_folder='../templates',
                static_folder='static')
    
    # 加载配置
    app.config.from_object(config[config_name])
    
    # 设置时区为中国标准时间
    # 在Windows系统上，时区设置通过pytz库在应用层面处理
    try:
        os.environ['TZ'] = 'Asia/Shanghai'
        time.tzset()  # 仅在支持的系统上有效
    except AttributeError:
        # Windows系统不支持time.tzset()，使用pytz进行时区转换
        pass
    
    # 初始化日志系统
    setup_logging(log_level=app.config.get('LOG_LEVEL', 'INFO'))
    app_logger.info(f"开始初始化应用，配置环境: {config_name}")
    
    # 初始化数据库
    db_manager = DatabaseManager()
    app_logger.info("数据库初始化完成")
    
    # 注册API蓝图
    app.register_blueprint(api_bp)
    app_logger.info("API蓝图注册完成")
    
    # 主页路由
    @app.route('/')
    def index():
        """主页路由"""
        app_logger.info("主页被访问")
        return render_template('index.html')
    
    # 各功能页面路由
    @app.route('/environments')
    def environments():
        return render_template('environments.html')
    
    @app.route('/projects')
    def projects():
        return render_template('projects.html')
    
    @app.route('/interfaces')
    def interfaces():
        return render_template('interfaces.html')
    
    @app.route('/testcases')
    def testcases():
        return render_template('testcases.html')
    
    @app.route('/testdata')
    def testdata():
        return render_template('testdata.html')
    
    @app.route('/emailconfigs')
    def emailconfigs():
        return render_template('emailconfigs.html')
    
    @app.route('/scheduledtasks')
    def scheduledtasks():
        return render_template('scheduledtasks.html')
    
    @app.route('/execution')
    def execution():
        return render_template('execution.html')
    
    @app.route('/reports')
    def reports():
        return render_template('reports.html')
    
    app_logger.info("应用创建完成")
    return app


# 创建应用实例
config_name = os.environ.get('FLASK_CONFIG', 'default')
application = create_app(config_name)


if __name__ == '__main__':
    # 从环境变量获取配置
    config_name = os.environ.get('FLASK_CONFIG', 'default')
    port = int(os.environ.get('PORT', 5000))
    host = os.environ.get('HOST', '0.0.0.0')
    debug = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    
    app_logger.info(f"启动应用，配置环境: {config_name}")
    app_logger.info(f"监听地址: {host}:{port}")
    app_logger.info(f"调试模式: {'启用' if debug else '禁用'}")
    
    # 创建应用实例并启动
    app = create_app(config_name)
    app.run(
        host=host,
        port=port,
        debug=debug
    )