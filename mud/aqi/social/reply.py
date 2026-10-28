"""回复形状守卫：空/纯空白不发送；分段交给 AstrBot。"""


def has_content(text):
    return bool(str(text or "").strip())
