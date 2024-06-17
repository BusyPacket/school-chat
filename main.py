from model import create_app, socketio

app = create_app(debug=False)

# 启动参数从 config.toml 中获取
if __name__ == "__main__":
    import toml

    config = toml.load("config.toml")
    socketio.run(
        app,
        host=config["server"]["host"],
        port=config["server"]["port"],
        debug=config["server"]["debug"],
        allow_unsafe_werkzeug=True,
        use_reloader=True,
        log_output=False,
    )
