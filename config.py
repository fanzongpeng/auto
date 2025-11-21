"""
接口自动化测试平台配置文件
"""

import os

# 基础配置
class Config:
    """基础配置类"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'hard-to-guess-string'
    JSON_AS_ASCII = False  # 支持中文输出
    
    # 数据库配置
    DATABASE_PATH = os.environ.get('DATABASE_PATH') or 'test_platform.db'
    
    # 日志配置
    LOG_LEVEL = os.environ.get('LOG_LEVEL') or 'INFO'
    LOG_DIR = os.environ.get('LOG_DIR') or 'logs'
    
    # 请求配置
    REQUEST_TIMEOUT = int(os.environ.get('REQUEST_TIMEOUT', 30))  # 请求超时时间，秒
    
    # 测试执行配置
    MAX_CONCURRENT_TESTS = int(os.environ.get('MAX_CONCURRENT_TESTS', 5))  # 最大并发测试数


# 开发环境配置
class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    LOG_LEVEL = 'DEBUG'


# 生产环境配置
class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'prod-secret-key-change-in-production'


# 测试环境配置
class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    DATABASE_PATH = ':memory:'  # 使用内存数据库进行测试


# 配置字典
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}