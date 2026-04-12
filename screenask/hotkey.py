import keyboard


def start_hotkey_listener(callback, hotkey="ctrl+shift+r"):
    keyboard.add_hotkey(hotkey, callback)
