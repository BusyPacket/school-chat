import os
from urllib.parse import quote
from flask import Blueprint, request, jsonify, send_file, abort
from flask_login import login_required, current_user

from model.log import logger
from model.decorator import state_check_required


app_cloud_disk = Blueprint("app_cloud_disk", __name__)

cloud_private_max_size = 1 # GB 单位

# 单位换算
def size_units(size_bytes):
    units = ['bytes', 'KB', 'MB', 'GB', 'TB']
    unit_index = 0
    while size_bytes > 1024 and unit_index < len(units) - 1:
        size_bytes /= 1024
        unit_index += 1

    return f"{size_bytes:.2f} {units[unit_index]}"


def total_use(path):
    total_size = 0
    for dirpath, dirnames, filenames in os.walk(path):
        for f in filenames:
            fp = os.path.join(dirpath, f)
            if os.path.isfile(fp):
                total_size += os.path.getsize(fp)
    return total_size / 1024 / 1024 / 1024 # 返回 GB 单位


# 私人盘信息返回 api
@app_cloud_disk.route('/cloud_private_list', methods=['GET'])
@login_required
@state_check_required
def cloud_private():
    user_root_path = os.path.join(os.getcwd(), 'data/private_disk/', current_user.uid)
    os.makedirs(user_root_path, exist_ok=True)

    files = os.listdir(user_root_path)
    files_list = []
    for file_name in files:
        path = os.path.join(user_root_path, file_name)
        file_size = size_units(os.path.getsize(path))
        file_ctime = int(os.path.getctime(path))
        files_list.append({"name": file_name, "size": file_size, "ctime": file_ctime})

    disk_info = {
        "max_size" : cloud_private_max_size,
        "use_size" : total_use(user_root_path),
        "files_list" : files_list
    }

    return jsonify(disk_info)


# 私人盘上传文件 api
@app_cloud_disk.route('/cloud_private/upload', methods=['POST'])
@login_required
@state_check_required
def upload_file():
    user_root_path = os.path.join(os.getcwd(), 'data/private_disk/', current_user.uid)
    if total_use(user_root_path) >= cloud_private_max_size:
        return jsonify({'msg': '云盘空间已满'})
    else:
        file = request.files['file']
        if file:
            os.makedirs(user_root_path, exist_ok=True)
            file.save(os.path.join(user_root_path, file.filename))
            logger.info(f"用户id为{current_user.uid}（{current_user.username}）的用户上传了一个文件")
            return jsonify({'msg': '上传文件成功'})
        else:
            logger.info(f"用户id为{current_user.uid}（{current_user.username}）的用户试图上传一个空文件")
            return jsonify({'msg': '上传文件为空'})


# 私人盘下载文件 api
@app_cloud_disk.route('/cloud_private/download/<filename>')
@login_required
@state_check_required
def download_file(filename):
    user_root_path = os.path.join(os.getcwd(), 'data/private_disk/', current_user.uid)
    print(os.listdir(user_root_path))
    encoded_filename = quote(filename)
    file_path = os.path.join(user_root_path, filename)
    print(file_path)
    if os.path.isfile(file_path):
        return send_file(
            file_path,
            as_attachment=True,
            download_name=encoded_filename
        )
    return abort(404)


# 私人盘删除文件 api
@app_cloud_disk.route('/cloud_private/delete/<filename>')
@login_required
@state_check_required
def delete_file(filename):
    file_path = os.path.join(os.getcwd(), 'data/private_disk/', current_user.uid, filename)
    print(file_path)
    if filename and os.path.exists(file_path):
        try:         
            os.remove(file_path)
            return 'File deleted successfully'
        except Exception as e:
            return f'Error deleting file: {str(e)}'
    else:
        return 'File not found'
