import json
from flask import Flask, render_template, redirect, url_for, Response, jsonify
from flask_login import LoginManager, login_required, logout_user, current_user
from flask_socketio import SocketIO

socketio = SocketIO()
print("socketio 已被实例化")


def create_app(debug=True):
    """Create an application."""
    app = Flask(__name__)

    from flask_cors import CORS

    CORS(app)  # flask app 的跨域需要单独处理

    app.template_folder = "../templates"
    app.static_folder = "../static"

    app.config["SECRET_KEY"] = "secret"
    app.config["JSON_SORT_KEYS"] = False

    # from . import socketioAPP  # 导入socketio 路由，切记定义之后需要导入，不然不起作用！！！
    # from .App1 import app1 # 导入蓝图
    # from .App2 import app2

    # 初始化登录管理器
    login_manager = LoginManager(app)
    login_manager.init_app(app)

    from model.utils import User, make_file_name, get_timestamp, check_ip_range
    from model.decorator import state_check_required, check_access
    from model.db_mgr import DBManager
    from model.user_mgr import app_user_mgr
    from model.config_mgr import config_mgr
    from model.chat import app_chat, init_chat_channels
    from model.resource import app_resource
    from model.cloud_disk import app_cloud_disk
    from model.update_page import app_update_page, make_update_html
    from model.channel_mgr import app_channel_mgr
    from model.note import app_note

    # 注册蓝图
    app.register_blueprint(app_chat)
    app.register_blueprint(app_resource)
    app.register_blueprint(app_cloud_disk)
    app.register_blueprint(app_update_page)
    app.register_blueprint(app_user_mgr)
    app.register_blueprint(app_channel_mgr)
    app.register_blueprint(app_note)

    socketio.init_app(
        app, cors_allowed_origins="*"
    )  # 将app注册到socketio中。这里的跨域只能解决socketio连接的跨域问题，不能解决flask app（http连接）的跨域问题
    init_chat_channels(socketio)  # 初始化聊天室频道

    # 未授权的用户重定向到登录页面
    @login_manager.unauthorized_handler
    def unauthorized():
        return redirect(url_for("login"))  # 重定向

    # 管理登录状态的，这个函数是在每次请求时被调用的，它需要从用户 ID 重新创建一个 User 对象
    # 这是因为 User 对象并不会在请求之间保持，所以我们需要在每次请求开始时重新创建它
    @login_manager.user_loader
    def load_user(user_id):
        db = DBManager()
        userinfo = db.query_user_data("userinfo", "id", user_id)
        return User(**userinfo) if userinfo else None
        db.close_connection()

    # 获取当前登录用户的信息
    @app.route("/get_userinfo")
    def get_userinfo():
        if current_user.is_authenticated:
            username = current_user.username
            db = DBManager()
            userinfo = db.query_user_data("userinfo", "username", username)
            db.close_connection()
            if userinfo:
                userinfo.pop("password")
                response = Response(
                    json.dumps(userinfo, sort_keys=False), mimetype="application/json"
                )
                return response
            return jsonify(error="Not logged in"), 401
        return jsonify(error="Not logged in"), 401

    # 访问根目录重定向到登录
    @app.route("/")
    def default():
        return redirect(url_for("login"))  # 重定向

    @app.route("/login", methods=["GET"])
    def login():
        return render_template("login.html")

    # 首页模块
    @app.route("/index")
    @login_required
    @state_check_required
    def index_html():
        return render_template("index.html")

    @app.route("/personal_center", methods=["GET"])
    @login_required
    @state_check_required
    def personal_center_html():
        return render_template("personal.html")

    @app.route("/chat", methods=["GET"])
    @login_required
    @state_check_required
    def chat():
        # title = "聊天室"
        title = "."
        return render_template("chat.html", title=title)

    # 管理模块
    @app.route("/manager", methods=["GET"])
    @login_required
    @state_check_required
    def get_manager_html():
        title = "管理中心"
        return render_template("manager.html", title=title)

    # 网盘模块
    @app.route("/cloud", methods=["GET"])
    @login_required
    @state_check_required
    def cloud():
        title = "网盘"
        return render_template("cloud.html", title=title)

    # 笔记页面
    @app.route("/note", methods=["GET"])
    @login_required
    @state_check_required
    def note():
        title = "笔记"
        return render_template("note.html", title=title)

    # 退出登录模块
    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        return redirect(url_for("login"))

    return app
