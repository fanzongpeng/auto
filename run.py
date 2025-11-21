"""
接口自动化测试平台启动文件
用于启动整个应用
"""

import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.utils.logger import app_logger
from config import config
import argparse


def main():
    """
    主函数，启动应用
    """
    # 创建命令行参数解析器
    parser = argparse.ArgumentParser(description='接口自动化测试平台')
    parser.add_argument('--host', type=str, default='0.0.0.0', help='服务器主机地址 (默认: 0.0.0.0)')
    parser.add_argument('--port', type=int, default=5000, help='服务器端口 (默认: 5000)')
    parser.add_argument('--config', type=str, default='default', 
                       choices=['development', 'production', 'testing', 'default'],
                       help='配置环境 (默认: default)')
    parser.add_argument('--debug', action='store_true', help='启用调试模式')
    
    args = parser.parse_args()
    
    app_logger.info(f"开始启动接口自动化测试平台")
    app_logger.info(f"配置环境: {args.config}")
    app_logger.info(f"服务器地址: {args.host}:{args.port}")
    app_logger.info(f"调试模式: {'启用' if args.debug else '禁用'}")
    
    try:
        # 创建应用实例
        app = create_app(args.config)
        
        # 启动Flask应用
        app.run(
            host=args.host,
            port=args.port,
            debug=args.debug
        )
    except KeyboardInterrupt:
        app_logger.info("接收到中断信号，正在关闭服务器...")
    except Exception as e:
        app_logger.error(f"启动服务器时发生错误: {e}")
        sys.exit(1)
    finally:
        app_logger.info("服务器已关闭")


if __name__ == '__main__':
    main()