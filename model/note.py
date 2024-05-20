from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from model.decorator import state_check_required
from model.db_mgr import DBManager

app_note = Blueprint("app_note", __name__)

@app_note.route('/note/<action>', methods=['GET', 'POST'])
@login_required
@state_check_required
def note_action(action):
    db = DBManager()
    if action == 'list_note':
        result = db.query_user_note_list(current_user.uid)

    elif action == 'add_note':
        note_name = request.form['note_name'].strip() # strip 去前后的空格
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
        note_name = request.form['note_name'].strip() # strip 去前后的空格
        result = db.rename_note(note_id, note_name)

    elif action == 'rm_note':
        note_id = request.form['note_id']
        result = db.rm_note(note_id)

    else:
        result = "未知的笔记操作"

    db.close_connection()
    return jsonify({'msg': result})
