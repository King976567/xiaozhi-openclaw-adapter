"""日志配置"""
import logging
import sys


def setup_logging():
    """配置日志"""
    # 创建 logger
    logger = logging.getLogger("xiaozhi")
    logger.setLevel(logging.INFO)
    
    # 控制台 handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(logging.INFO)
    
    # 格式
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    handler.setFormatter(formatter)
    
    logger.addHandler(handler)
    
    return logger
