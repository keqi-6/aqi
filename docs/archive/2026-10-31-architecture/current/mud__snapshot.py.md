# mud/snapshot.py

> `snapshot` · 94 行 · 状态 entry · 最后提交 2026-10-28 18:10

跨设备快照：SQLite 一致备份 + 核心状态 + manifest。不碰 QQ/token。

| 行 | 函数 | 签名 | 作用 | 调用 | 被调用 | 状态 |
|---|---|---|---|---|---|---|
| 15 | `_sha` | `(path)` | — | — | mud/snapshot.py:23 create | internal |
| 23 | `create` | `(root, out_dir, keep, tag)` | — | mud/snapshot.py:15 _sha | mud/aqi2/tests/test_snapshot_restore.py:17 test_create_restore_roundtrip, mud/aqi2/tests/test_snapshot.py:22 test_snapshot_has_manifest_and_core_files, mud/aqi2/tests/test_snapshot.py:34 test_keep_retention | internal |
| 72 | `restore` | `(path, root)` | 解包快照到 root；拒绝路径穿越；store.db 做 integrity_check。 | — | mud/aqi2/tests/test_snapshot_restore.py:17 test_create_restore_roundtrip | test-only |

## import

- `hashlib`   (L2)
- `json`   (L3)
- `os`   (L4)
- `sqlite3`   (L5)
- `tarfile`   (L6)
- `tempfile`   (L7)
- `time`   (L8)
- `shutil`   (L61)