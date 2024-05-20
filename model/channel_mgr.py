import os, json
from flask import Blueprint, request, jsonify, Response
from flask_login import login_required
from model.decorator import state_check_required, check_access
from model.config_mgr import config_mgr
from model.chat import MySocketio
from . import socketio

app_channel_mgr = Blueprint("app_channel_mgr", __name__)

@app_channel_mgr.route('/manager/channel', methods=['POST'])
@login_required
@state_check_required
@check_access('admins')
def channel_mgr():
    PREFIX_PATH = "/chat/channel/"

    form_type = request.form['form_type']

    if form_type == 'queryChannelTable':
        start = int(request.form['start'])
        length = int(request.form['length'])
        channelList = config_mgr.read_channel_show(start, length)
        response = Response(json.dumps(channelList, sort_keys=False), mimetype='application/json')
        return response

    elif form_type == 'add-channel':  
        namespace = request.form['namespace']
        full_namespace = PREFIX_PATH + namespace
        channel_name = request.form['channel-name']
        access_group = request.form['access-group']
        result = config_mgr.add_channel(namespace, channel_name, access_group)  
        socketio.on_namespace(MySocketio(full_namespace, channel_name, access_group))
        return jsonify({'msg': result})

    elif form_type == 'del-channel':
        namespace = request.form['namespace']
        full_namespace = PREFIX_PATH + namespace
        # logger.debug(socketio.server.namespace_handlers)
        if full_namespace in socketio.server.namespace_handlers:
            del socketio.server.namespace_handlers[full_namespace]
            result = config_mgr.del_channel(namespace)
        else:
            result = "该命名空间不存在"
        # logger.debug(socketio.server.namespace_handlers)
        return jsonify({'msg': result})
