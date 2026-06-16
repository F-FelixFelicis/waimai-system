# -*- coding: utf-8 -*-
# 外卖管理系统 - Flask 配置文件

import os

class Config:
    """应用配置"""
    # Flask — 生产环境必须通过环境变量设置
    SECRET_KEY = os.environ.get('SECRET_KEY', 'dev-secret-key-do-not-use-in-production')

    # MySQL 数据库配置
    MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
    MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))
    MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
    MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '123456')
    MYSQL_DATABASE = os.environ.get('MYSQL_DATABASE', 'takeout_management')
    MYSQL_CHARSET = 'utf8mb4'

    # 分页
    PAGE_SIZE = 10
