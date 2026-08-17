import os
import sys

import webview


class FileApi:
    """供网页调用的打开 / 保存文件接口。"""

    FILE_TYPES = (
        "Markdown 文件 (*.md;*.markdown)",
        "文本文件 (*.txt)",
        "所有文件 (*.*)",
    )

    @staticmethod
    def _read_text(path):
        for encoding in ("utf-8-sig", "gb18030", "utf-16"):
            try:
                with open(path, "r", encoding=encoding) as f:
                    return f.read()
            except (UnicodeDecodeError, UnicodeError):
                continue
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            return f.read()

    def open_file(self):
        window = webview.windows[0]
        result = window.create_file_dialog(webview.FileDialog.OPEN, file_types=self.FILE_TYPES)
        if not result:
            return None
        path = result[0]
        try:
            content = self._read_text(path)
        except Exception as e:
            return {"error": str(e)}
        return {"path": path, "name": os.path.basename(path), "content": content}

    def save_file(self, path, content):
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return {"ok": True, "path": path, "name": os.path.basename(path)}
        except Exception as e:
            return {"error": str(e)}

    def save_file_as(self, content, default_name="markdown.md"):
        window = webview.windows[0]
        result = window.create_file_dialog(
            webview.FileDialog.SAVE,
            save_filename=default_name,
            file_types=self.FILE_TYPES,
        )
        if not result:
            return None
        path = result[0]
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            return {"ok": True, "path": path, "name": os.path.basename(path)}
        except Exception as e:
            return {"error": str(e)}


def resource_path(relative):
    """兼容 PyInstaller 打包后的临时解压目录，以及源码直接运行的情况。"""
    base = getattr(sys, "_MEIPASS", None)
    if base is None:
        base = os.path.dirname(os.path.abspath(__file__))
        candidate = os.path.join(base, "outputs", relative)
        if os.path.exists(candidate):
            return candidate
    return os.path.join(base, relative)


def main():
    # 允许网页里的“导出 / 下载”按钮弹出保存对话框
    webview.settings["ALLOW_DOWNLOADS"] = True

    with open(resource_path("markdown-editor.html"), "r", encoding="utf-8") as f:
        html = f.read()

    webview.create_window(
        "Markdown 编辑器",
        html=html,
        width=1240,
        height=820,
        min_size=(760, 520),
        js_api=FileApi(),
    )
    webview.start()


if __name__ == "__main__":
    main()
