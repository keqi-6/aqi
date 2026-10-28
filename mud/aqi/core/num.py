"""数值读取：0 是有效值，缺失才是 unknown。"""

def num(d, k, default=999):
    v = (d or {}).get(k)
    return default if v is None else v
