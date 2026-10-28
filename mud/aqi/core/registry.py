"""插件内核：一切皆插件。
插件 = 目录 + plugin.json(清单) + main.py(钩子)。
内核只做：发现、加载、按优先级调度、隔离错误。
"""
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
import os as _os, sys as _sys
_sys.path.insert(0, _os.environ.get("AQI_MUD", "/opt/qqbot/mud"))
from aqi.core.paths import MUD
import importlib.util, json, os, sys, traceback
sys.path.insert(0, MUD + "")

PLUGIN_DIR = MUD + "/plugins"
HOOKS = {"on_start", "on_tick", "on_observe", "on_action", "on_chat", "recall", "tools", "on_stop",
         "stage_perceive", "stage_retrieve", "stage_propose", "stage_select", "stage_learn"}

class Plugin:
    def __init__(self, name, path, manifest, module):
        self.name = name; self.path = path
        self.manifest = manifest or {}; self.module = module
        self.priority = int(self.manifest.get("priority", 100))
        self.enabled = bool(self.manifest.get("enabled", True))
        self.errors = 0

    def call(self, hook, *args, **kw):
        fn = getattr(self.module, hook, None)
        if not callable(fn): return None
        try:
            return fn(*args, **kw)
        except Exception as e:
            self.errors += 1
            print(f"[registry] 插件 {self.name}.{hook} 出错: {e}")
            traceback.print_exc(limit=2)
            return None

class Registry:
    def __init__(self, root=PLUGIN_DIR):
        self.root = root
        self.plugins = []
        self.ctx = {}

    def discover(self):
        out = []
        if not os.path.isdir(self.root): return out
        for name in sorted(os.listdir(self.root)):
            d = os.path.join(self.root, name)
            if not os.path.isdir(d) or name.startswith("_"): continue
            mf = os.path.join(d, "plugin.json")
            main_py = os.path.join(d, "main.py")
            if not os.path.exists(mf) or not os.path.exists(main_py):
                print(f"[registry] 跳过 {name}: 缺 plugin.json 或 main.py"); continue
            try:
                manifest = json.load(open(mf, encoding="utf-8"))
            except Exception as e:
                print(f"[registry] 清单坏了: {name}: {e}"); continue
            if not isinstance(manifest, dict) or not manifest.get("name"):
                print(f"[registry] 跳过 {name}: 清单缺 name"); continue
            hooks = set(manifest.get("hooks") or [])
            bad = hooks - HOOKS
            if bad: print(f"[registry] {name} 声明了未知钩子 {bad}，已忽略")
            out.append((name, d, manifest))
        return out

    def load(self, ctx=None):
        self.ctx = ctx or {}
        self.plugins = []
        for name, d, manifest in self.discover():
            spec = importlib.util.spec_from_file_location(f"aqi_plugin_{name}", os.path.join(d, "main.py"))
            if spec is None: continue
            mod = importlib.util.module_from_spec(spec)
            try:
                spec.loader.exec_module(mod)
            except Exception as e:
                print(f"[registry] 加载 {name} 失败: {e}"); continue
            p = Plugin(name, d, manifest, mod)
            if p.enabled: self.plugins.append(p)
        self.plugins.sort(key=lambda p: p.priority)
        for p in self.plugins:
            p.call("on_start", self.ctx)
        return self

    def dispatch(self, hook, *args, **kw):
        """按优先级调用所有声明了该钩子的插件；返回收集到的非 None 结果。"""
        out = []
        for p in self.plugins:
            if hook not in set(p.manifest.get("hooks") or []): continue
            r = p.call(hook, *args, **kw)
            if r is not None: out.append((p.name, r))
        return out

    def status(self):
        return [{"name": p.name, "priority": p.priority, "hooks": p.manifest.get("hooks"),
                 "errors": p.errors} for p in self.plugins]

if __name__ == "__main__":
    r = Registry().load({"store": __import__("aqi.core.store", fromlist=["x"])})
    print(json.dumps(r.status(), ensure_ascii=False, indent=1))
