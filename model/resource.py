from urllib.parse import quote
from flask import Blueprint, request, jsonify, send_file, abort
from flask_login import login_required
from model.decorator import state_check_required
import os
import time

app_resource = Blueprint("app_resource", __name__)

STATION_PATH = os.path.join(os.getcwd(), "data/resource")


# 资源站信息返回 API
@app_resource.route("/resource_list", methods=["POST"])
@login_required
@state_check_required
def resource_list():
    result = station.query_resource_type(request.form["type"])
    return jsonify({"msg": result})


# 资源站下载 API
@app_resource.route("/resource_download/<filename>", methods=["GET"])
@login_required
@state_check_required
def resource_download(filename):
    try:
        encoded_filename = quote(filename)
        file_path = os.path.join(STATION_PATH, filename)
        return send_file(file_path, as_attachment=True, download_name=encoded_filename)
    except FileNotFoundError:
        abort(404)


class ResourceStation:
    def __init__(self, PATH):
        self.resource_pool = {
            "setup": [],
            "doc": [],
        }
        self.PATH = PATH
        os.makedirs(self.PATH, exist_ok=True)
        self._load_files()

    def _get_file_size(self, file_path):
        file_size = os.path.getsize(file_path)
        units = ["bytes", "KB", "MB", "GB", "TB"]
        unit_index = 0
        while file_size > 1024 and unit_index < len(units) - 1:
            file_size /= 1024
            unit_index += 1

        return f"{file_size:.2f} {units[unit_index]}"

    def _get_time(self):
        return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())

    def _load_files(self):
        for file in os.listdir(self.PATH):
            file_path = os.path.join(self.PATH, file)
            file_name = file
            file_extension = os.path.splitext(file)[1]
            file_size = self._get_file_size(file_path)
            if file_extension == ".exe":
                file_type = "setup"
            else:
                file_type = "doc"
            self.add_resource(file_type, {"name": file_name, "size": file_size})

    def add_resource(self, my_type, resource_info):
        self.resource_pool[my_type].append(resource_info)

    def query_resource_type(self, my_type):
        if my_type in self.resource_pool:
            return self.resource_pool[my_type]
        else:
            return "Resource not found"


station = ResourceStation(STATION_PATH)
