"""AQI-LIFE-20261102：情绪读回、重启与既有决策输入的离线回归。"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from aqi.core import runtime, store
from aqi.social import affect


class AffectPersistenceTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="aqi-affect-test-")
        self.addCleanup(directory.cleanup)
        self.directory = directory.name
        self.now = 1000.0
        for guard in (
            patch.object(runtime, "BASE", self.directory),
            patch.object(store, "DB", str(Path(self.directory) / "store.db")),
            patch.dict(os.environ, AQI_RUNTIME=self.directory, AQI_EMBED_DISABLED="1"),
            patch.object(affect, "time", SimpleNamespace(time=lambda: self.now)),
        ):
            guard.start()
            self.addCleanup(guard.stop)

    def pair(self):
        state = affect.current()
        return state["valence"], state["arousal"]

    def test_empty_state_keeps_defaults_without_writing(self):
        self.assertEqual(self.pair(), (0.0, 0.3))
        self.assertEqual(affect.current()["seeking"], 0.35)
        self.assertFalse(Path(runtime.path("affect")).exists())

    def test_legacy_partial_and_zero_fields(self):
        for saved, expected in (
            ({"valence": -0.4, "arousal": 0.0}, (-0.4, 0.0)),
            ({"valence": 0.4}, (0.4, 0.3)),
            ({"arousal": 0.7}, (0.0, 0.7)),
            ({"fear": 0.6}, (0.0, 0.3)),
        ):
            with self.subTest(saved=saved):
                runtime.save("affect", saved)
                self.assertEqual(self.pair(), expected)
                self.assertEqual(affect.current()["fear"], saved.get("fear", 0.1))

    def test_updates_accumulate_and_feel_preserves_pair(self):
        affect.apply(0.4, 0.2, "首次经历")
        self.assertEqual(self.pair(), (0.4, 0.5))
        affect.apply(-0.1, -0.1, "后续经历")
        self.assertEqual(self.pair(), (0.3, 0.4))
        affect.feel("fear", 0.2, "警觉")
        self.assertEqual(self.pair(), (0.3, 0.4))
        self.assertEqual(affect.current()["fear"], 0.3)
        self.assertEqual(affect.current()["why"], "警觉")

    def test_limits_survive_readback(self):
        affect.apply(10, 10)
        self.assertEqual(self.pair(), (1.0, 1.0))
        affect.apply(-20, -20)
        self.assertEqual(self.pair(), (-1.0, 0.0))

    def test_decay_and_read_only_observation(self):
        affect.apply(0.4, 0.2, "保存")
        affect.feel("fear", 0.7)
        path = Path(runtime.path("affect"))
        saved = path.read_bytes()
        self.now += 20 * 60  # 恐惧的一次半衰期，无真实等待。
        self.assertEqual(affect.current()["fear"], 0.4)
        self.assertEqual(affect.current()["care"], 0.18)
        self.assertEqual(affect.current()["play"], 0.1)
        self.assertEqual(path.read_bytes(), saved)
        affect.apply(-0.1, 0.0)
        self.assertEqual(affect.current()["fear"], 0.4)
        self.now += 20 * 60
        self.assertEqual(affect.current()["fear"], 0.2)

    def test_new_process_restores_saved_state(self):
        affect.apply(-0.4, 0.2, "跨进程经历")
        affect.feel("fear", 0.5)
        env = dict(os.environ, AQI_RUNTIME=self.directory, AQI_EMBED_DISABLED="1")
        result = subprocess.run(
            [sys.executable, str(Path(__file__).resolve()), "--read-state"],
            env=env, capture_output=True, text=True, check=True,
        )
        state = json.loads(result.stdout)
        self.assertEqual((state["valence"], state["arousal"]), (-0.4, 0.5))
        self.assertEqual(state["fear"], 0.6)
        self.assertEqual(state["why"], "跨进程经历")

    def test_persisted_emotion_reaches_context_block(self):
        """情绪必须真的进决策输入。

        原先走 `utility.considerations("心情")`，而 utility 在 P2「候选即原始
        可得物」之后就没有调用方了——那条断言证明的是一条死路。这里改验真实
        路径：落盘的 affect → context._b_affect → 上下文块（mind.decide 用它）。
        """
        from aqi.mind import context
        self.assertEqual(context._b_affect({}, {}), ("", 0.0))
        runtime.save("affect", {"panic": 0.6})
        text, score = context._b_affect({}, {})
        self.assertEqual(score, 0.9)
        self.assertIn("失落", text)


if __name__ == "__main__":
    if sys.argv[1:] == ["--read-state"]:
        with patch.object(affect, "time", SimpleNamespace(time=lambda: 1000.0)):
            print(json.dumps(affect.current(), ensure_ascii=False))
    else:
        unittest.main()
