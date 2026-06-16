# -*- coding: utf-8 -*-
# 外卖管理系统 - Flask 主应用入口

from flask import Flask, send_from_directory
from flask_cors import CORS
import os

from config import Config
from routes.customer import customer_bp
from routes.merchant import merchant_bp
from routes.dish import dish_bp
from routes.cart import cart_bp
from routes.order import order_bp


def create_app():
    """创建并配置Flask应用"""
    app = Flask(__name__, static_folder=None)
    app.config.from_object(Config)

    # 启用跨域（生产环境应限制具体域名）
    allowed_origins = os.environ.get('CORS_ORIGINS', 'http://localhost:5000').split(',')
    CORS(app, supports_credentials=True, origins=allowed_origins)

    # 注册蓝图
    app.register_blueprint(customer_bp)
    app.register_blueprint(merchant_bp)
    app.register_blueprint(dish_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(order_bp)

    # 前端静态文件服务
    frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend')

    @app.route('/')
    def index():
        return send_from_directory(frontend_dir, 'index.html')

    @app.route('/<path:filename>')
    def serve_static(filename):
        if os.path.exists(os.path.join(frontend_dir, filename)):
            return send_from_directory(frontend_dir, filename)
        return send_from_directory(frontend_dir, 'index.html')

    @app.route('/customer/<path:filename>')
    def serve_customer(filename):
        return send_from_directory(os.path.join(frontend_dir, 'customer'), filename)

    @app.route('/merchant/<path:filename>')
    def serve_merchant(filename):
        return send_from_directory(os.path.join(frontend_dir, 'merchant'), filename)

    # 健康检查
    @app.route('/api/health')
    def health():
        return {'status': 'ok', 'service': 'takeout-management'}

    return app


if __name__ == '__main__':
    app = create_app()
    print('=' * 60)
    print('外卖管理系统后端服务启动中...')
    print('API地址: http://localhost:5000')
    print('用户端: http://localhost:5000/customer/login.html')
    print('商家端: http://localhost:5000/merchant/login.html')
    print('=' * 60)
    debug = os.environ.get('FLASK_DEBUG', '0') == '1'
    app.run(host='0.0.0.0', port=5000, debug=debug, use_reloader=debug)
