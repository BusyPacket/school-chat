import json
import os

from model.utils import *
from model.db_mgr import DBManager
from model.user_handle import check_login, register, change_username, change_password, submit_work_order, manager_editUser
from model.my_socket_io import MySocketio
from model.config_editer import *
from model.resource import station
from flask_socketio import SocketIO
from werkzeug.utils import secure_filename
from pathlib import Path
import toml


app = Flask(__name__)
app.config ['JSON_SORT_KEYS'] = False
app.secret_key = 'your_secret_key_here'

config = toml.load('config.toml') # 读取配置文件

# socketio = SocketIO(app) 
socketio = SocketIO(app, cors_allowed_origins='*') # 解决跨域问题

# 初始化登录管理器
login_manager = LoginManager(app)
login_manager.init_app(app)

# 初始化频道列表
for channel in config['chat']['channels']:
    socketio.on_namespace(MySocketio('/chat/' + channel['namespace'], channel['channel_name'], channel['access_group']))

# 未授权的用户重定向到登录页面
@login_manager.unauthorized_handler
def unauthorized():
    return redirect(url_for('login'))  # 重定向


# 管理登录状态的，这个函数是在每次请求时被调用的，它需要从用户 ID 重新创建一个 User 对象
# 这是因为 User 对象并不会在请求之间保持，所以我们需要在每次请求开始时重新创建它
@login_manager.user_loader
def load_user(user_id):
    db = DBManager()
    userinfo = db.query_user_data('userinfo', 'id', user_id)
    return User(**userinfo) if userinfo else None
    db.close_connection()

# 权限检查装饰器
def check_access(access_group):
    def decorator(func):
        def wrapper(*args, **kwargs):
            # 假设 `current_user` 和 `groups` 是已经定义好的
            if access_group in current_user.groups:
                return func(*args, **kwargs)
            else:
                raise PermissionError("当前用户没有访问权限")
        return wrapper
    return decorator

# 获取当前登录用户的信息
@app.route('/get_userinfo')
def get_userinfo():
    if current_user.is_authenticated:
        username = current_user.username
        db = DBManager()
        userinfo = db.query_user_data('userinfo', 'username', username)
        db.close_connection()
        userinfo.pop('password')
        response = Response(json.dumps(userinfo, sort_keys=False), mimetype='application/json')
        return response
    else:
        return jsonify(error='Not logged in'), 401


# 访问根目录重定向到登录
@app.route('/')
def default():
    return redirect(url_for('login'))  # 重定向


# 首页模块
@app.route('/index')
@login_required
def index():
    return render_template('index.html')


# 登录注册模块
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        form_type = request.form['form_type']
        if form_type == "form_login":
            username = request.form['login_username']
            password = request.form['login_password']

            result = check_login(username, password)
            return jsonify({'login_msg': result})

        elif form_type == "form_register":
            username = request.form['register_username']
            password = request.form['register_password']
            password_again = request.form['register_password_again']

            result = register(username, password, password_again, '1', '0')
            return jsonify({'register_msg': result})

        else:
            logger.warning("客户端在登录页发送了未知的表单类型")
    else:
        return render_template('login.html')


# 个人中心模块
@app.route('/personal_center', methods=['GET', 'POST'])
@login_required
def personal_center():
    if request.method == 'POST':
        form_type = request.form['form_type']
        username = current_user.username
        if form_type == "change_username":
            new_username = request.form['new_username']

            result = change_username(username, new_username)
            return jsonify({'change_username_msg': result})

        elif form_type == "change_password":
            old_passowrd = request.form['old_passowrd']
            new_passowrd = request.form['new_passowrd']
            new_passowrd_again = request.form['new_passowrd_again']

            result = change_password(username, old_passowrd, new_passowrd, new_passowrd_again)
            return jsonify({'change_password_msg': result})

        elif form_type == "submit_work_order":
            issue = request.form['issue']

            result = submit_work_order(username, issue)
            return jsonify({'submit_work_order_msg': result})

        else:
            logger.warning(f"用户{username}在个人中心发送了未知表单类型")
    else:
        return render_template('personal.html')


# 聊天部分
@app.route('/api/get_channels', methods=['GET'])
@login_required
def get_channels():
    config = toml.load('config.toml')
    json_dict = {
        'channels': config['chat']['channels']
    }
    return jsonify(json_dict)


@app.route('/chat')
@login_required
def chat():
    title = "聊天室"
    return render_template('chat.html', title=title)


@app.route('/upload_static', methods=['POST'])
@login_required
def upload_static():
    # 分类上传的静态资源
    if 'static_img' in request.files:
        file = request.files['static_img']
        file_type = 'img'
    elif 'static_file' in request.files:
        file = request.files['static_file']
        file_type = 'file'
    else:
        return 'No file part', 400

    if file:
        # 获取并处理文件名
        o_filename = file.filename
        fileExtension = Path(o_filename)
        timestamp = get_timestamp()
        filename = make_file_name(fileExtension, timestamp)

        # 目录处理
        current_dir = os.path.dirname(os.path.abspath(__file__))  # 获取当前 Python 程序文件的目录
        # parent_dir = os.path.dirname(current_dir)  # 获取当前目录的上一级目录
        if file_type == 'img':
            upload_folder = os.path.join(current_dir, 'static', 'chat_tmp', 'img')  # 设置相对路径
        elif file_type == 'file':
            upload_folder = os.path.join(current_dir, 'static', 'chat_tmp', 'file')
        else:
            return 'unknown type', 400

        os.makedirs(upload_folder, exist_ok=True)  # 确保上传路径存在，如果不存在则创建
        # 保存文件
        file.save(os.path.join(upload_folder, filename))
        return jsonify(filename)

    return 'Something went wrong', 400


# 管理模块
@app.route('/manager', methods=['GET', 'POST'])
@login_required
@check_access('admins')
def manager():
    def delPassword(userinfo):
        if userinfo:
            userinfo.pop('password')
        return userinfo

    if request.method == 'POST':
        form_type = request.form['form_type']
        if form_type == "queryUserTable":
            start = int(request.form['start'])
            length = int(request.form['length'])
            db = DBManager()
            userList = db.query_user_table(start, length)
            db.close_connection()
            response = Response(json.dumps(userList, sort_keys=False), mimetype='application/json')
            return response

        elif form_type == "query-user":
            db = DBManager()
            userinfo = db.query_user_data('userinfo', 'username', request.form['username'])
            db.close_connection()
            userinfo = delPassword(userinfo)
            if userinfo == None:
                userinfo = {
                "msg": "该用户不存在"
            }
            response = Response(json.dumps(userinfo, sort_keys=False), mimetype='application/json')
            return response

        elif form_type == 'add-user':
            username = request.form['username']
            password = request.form['password']
            password_again = request.form['password-again']
            state = request.form['state']
            admin = request.form['admin']
            result = register(username, password, password_again, state, admin)
            return jsonify({'msg': result})

        elif form_type == 'remove-user':
            userId = request.form['user-id']
            db = DBManager()
            result = db.delete_data('userinfo', userId)
            db.close_connection()
            return jsonify({'msg': result})

        elif form_type == 'edit-user':
            userId = request.form['user-id']
            editType = request.form['edit-user-radio']
            data = request.form['value']
            result = manager_editUser(editType, data, userId)
            return jsonify({'msg': result})

        elif form_type == 'queryChannelTable':
            start = int(request.form['start'])
            length = int(request.form['length'])
            channelList = read_channel_show(start, length)
            response = Response(json.dumps(channelList, sort_keys=False), mimetype='application/json')
            return response

        elif form_type == 'add-channel':
            namespace = request.form['namespace']
            channel_name = request.form['channel-name']
            access_group = request.form['access-group']
            result = add_channel(namespace, channel_name, access_group)
            socketio.on_namespace(MySocketio('/chat/' + namespace, channel_name, access_group))
            return jsonify({'msg': result})

        elif form_type == 'del-channel':
            namespace = request.form['namespace']
            # logger.debug(socketio.server.namespace_handlers)
            if namespace in socketio.server.namespace_handlers:
                del socketio.server.namespace_handlers['/chat/' + namespace]
                result = del_channel(namespace)
            else:
                result = "该命名空间不存在"
            # logger.debug(socketio.server.namespace_handlers)
            return jsonify({'msg': result})

        elif form_type == 'queryIssueTable':
            start = int(request.form['start'])
            length = int(request.form['length'])

            db = DBManager()
            issueList = db.query_issue_table(start, length)
            db.close_connection()

            response = Response(json.dumps(issueList, sort_keys=False), mimetype='application/json')
            return response

        elif form_type == 'del-issue':
            issueId = request.form['issue-id']
            db = DBManager()
            result = db.delete_data('issue_list', issueId)
            db.close_connection()
            return jsonify({'msg': result})

        else:
            return jsonify({'msg': '非法操作！未知的操作类型'})

    else:
        title = "管理中心"
        return render_template('manager.html', title=title)


# 网盘模块
@app.route('/cloud', methods=['GET', 'POST'])
@login_required
def cloud():
    if request.method == 'POST':
        form_type = request.form['form_type']
        if form_type == "":
            pass
    else:
        title = "网盘"
        return render_template('cloud.html', title=title)

# 资源站信息返回 api
@app.route('/cloud_resource', methods=['GET', 'POST'])
@login_required
def cloud_resource():
    if request.method == 'POST':
        result = station.query_resource_type(request.form['type'])
        return jsonify({'msg': result})

# 私人盘信息返回 api
@app.route('/cloud_private_list', methods=['GET', 'POST'])
@login_required
def cloud_private():
    # private_disk = PrivateDisk(current_user.uid)
    # self.max_capacity = 1073741824 # 1GB
    directory = './data/private_disk/' + current_user.uid + '/'
    os.makedirs(directory, exist_ok=True)
    files = os.listdir(directory)
    files_list = []
    for file in files:
        file_name = file
        if file_name == current_user.uid + '_config.toml':
            continue
        file_size = get_file_size(directory + file)
        file_ctime = os.path.getctime(directory + file)
        files_list.append({"name": file_name, "size": file_size, "ctime": file_ctime})

    def get_total_directory_size(directory):
        total_size = 0
        for dirpath, dirnames, filenames in os.walk(directory):
            for f in filenames:
                fp = os.path.join(dirpath, f)
                if os.path.isfile(fp):
                    total_size += os.path.getsize(fp)
        return total_size / 1024 / 1024 / 1024

    disk_info = {
        "max_size" : 1,
        "use_size" : get_total_directory_size(directory),
        "files_list" : files_list
    }
    return jsonify(disk_info)

# 私人盘上传文件 api
@app.route('/cloud_private/upload', methods=['POST'])
@login_required
def upload_file():
    file = request.files['file']
    if file:
        directory = './data/private_disk/' + current_user.uid + '/'
        os.makedirs(directory, exist_ok=True)
        if not os.path.exists(directory + f'{current_user.uid}_config.toml'):
            init_user_disk(current_user.uid)
        filename = file.filename
        file.save(os.path.join(directory, filename))
        user_disk_usage_add(current_user.uid, get_file_size_int(directory + filename))
        return jsonify("upload is ok")
    else:
        return 'Something went wrong', 400


@app.route('/cloud_private/get_use_percentage')
@login_required
def get_use_percentage():
    file = './data/private_disk/' + current_user.uid + f'/{current_user.uid}_config.toml'
    return jsonify(toml.load(file))


# 私人盘下载文件 api
@app.route('/cloud_private/download/<filename>')
@login_required
def download_file(filename):
    directory = './data/private_disk/' + current_user.uid
    try:
        return send_from_directory(directory, filename, as_attachment=True)
    except FileNotFoundError:
        abort(404)


# 私人盘删除文件 api
@app.route('/cloud_private/delete/<filename>')
@login_required
def delete_file(filename):
    directory = './data/private_disk/' + current_user.uid
    if filename:
        try:
            file_path = os.path.join(directory, filename)
            if os.path.exists(file_path):
                user_disk_usage_subtract(current_user.uid, get_file_size_int(directory + f'/{filename}'))
                os.remove(file_path)
                return 'File deleted successfully'
            else:
                return 'File not found'
        except Exception as e:
            return f'Error deleting file: {str(e)}'
    else:
        return 'No filename provided'

# 笔记页面
@app.route('/note', methods = ['GET'])
@login_required
def note():
    title = "笔记"
    return render_template('note.html', title=title)

# 笔记 API
@app.route('/note/<action>', methods=['GET', 'POST'])
@login_required
def note_action(action):
    db = DBManager()
    if action == 'list_note':
        result = db.query_user_note_list(current_user.uid)

    elif action == 'add_note':
        note_name = request.form['note_name']
        result = db.add_user_note(current_user.uid , str(note_name))
    
    elif action == 'query_note_data':
        note_id = request.form['note_id']
        result = db.query_note_data(note_id)

    elif action == 'save_note':
        note_id = request.form['note_id']
        ntoe_data = request.form['note_data']
        result = db.save_user_note(note_id, ntoe_data)

    elif action == 'rename_note':
        note_id = request.form['note_id']
        note_name = request.form['note_name']
        result = db.rename_note(note_id, note_name)

    elif action == 'rm_note':
        note_id = request.form['note_id']
        result = db.rm_note(note_id)

    else:
        result = "未知的笔记操作"

    db.close_connection()
    return jsonify({'msg': result})


# 退出登录模块
@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))


# school_chat 启动！
if __name__ == "__main__":
    socketio.run(app, host = config['server']['host'], port = config['server']['port'], debug = config['server']['debug'], allow_unsafe_werkzeug=True)
