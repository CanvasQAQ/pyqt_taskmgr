import ctypes

def ansi_to_html_py(ansi_text: bytes, buffer_size: int = 1048576) -> str:
    """Convert ANSI text to HTML using C library"""
    from . import get_resource_path
    lib_path = get_resource_path("lib/libansi_to_html.so")
    lib = ctypes.CDLL(lib_path)
    lib.ansi_to_html.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_size_t]

    output_buf = ctypes.create_string_buffer(buffer_size)
    lib.ansi_to_html(ansi_text, output_buf, buffer_size)
    return output_buf.value.decode()

def parse_ansi(text_edit, ansi_text, auto_scroll):
    """Parse ANSI text and insert into text edit"""
    ansi_b = ansi_text.encode("utf-8")
    html = ansi_to_html_py(ansi_b)
    text_edit.insertHtml(html)
    cursor = text_edit.textCursor()
    text_edit.setTextCursor(cursor)
    text_edit.ensureCursorVisible()

def parse_ansi_only(ansi_text):
    """Parse ANSI text to HTML only"""
    ansi_b = ansi_text.encode("utf-8")
    html = ansi_to_html_py(ansi_b)
    return html