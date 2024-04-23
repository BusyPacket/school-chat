# 功能

-   笔记页面
    -   前端点击保存提交，后端检查长度，不得大于 2GB
-   网盘后端的配额限制
-   展示更新日志，md 格式转 html

    note_list_json:
    note_json:
    {
    note_name
    last_save_time
    data;
    }
    api:
    list_note
    add_note
    save_note
    rm_note
    rename_note
    export_note
    query_note_data
