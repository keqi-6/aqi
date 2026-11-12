"""R#21：删掉 8 个既无调用者、也无副作用的查询封装。

它们不是"一向没人用"的死代码，每一个都曾经有调用者，是在三次架构决策里被
连带废掉的，只是一直没跟着删：

- 9073103（P2「候选只枚举原始可得，语义交心智」）废掉 stage_retrieve 里
  按语义生成路线的逻辑，known_food / known_bed 的调用随之消失。
- 301b0e7（去掉 BFS，方向只作信息）删了 next_frontier，unexplored 失去唯一
  调用者（unexplored / novel_direction 已在 R#22 一并删除）。
- d8ad4b4（删程序打分层与三个只读投影）删了 utility.py，它调用的
  valuation 类函数全部失去调用者，weight_for 已在 R#19 处理。

这 8 条经 AST 精确核验：全仓库零真实引用（不含子串误命中，例如
stage_retrieve 插件、matching_step 测试名），且函数体只读不写——没有
runtime.save、没调 LLM、不改 world。删掉不损失能力：

- retrieve 只是 S.query 的封装，而混合检索（rel*0.35 + vec*0.35 + …）本身
  在 store.query() 里实现，向量能力不受影响；
- known_food / known_bed 只是 places.known(...) 的查询封装，地点知识本身活着；
- 其余五条都是纯计算或纯读取。

对照 d8ad4b4 的判断标准：那批函数被删的理由是"生产里没有调用方，只被各自的
测试引用"。这 8 条连测试都没引用，标准更宽。
"""
import os
import sys
import tempfile

os.environ.setdefault("AQI_RUNTIME", tempfile.mkdtemp(prefix="aqi-r21-runtime-"))
os.environ.setdefault("AQI_DATA", tempfile.mkdtemp(prefix="aqi-r21-data-"))
HERE = os.path.dirname(__file__)
MUD = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, MUD)

GONE = {
    "aqi/memory/skills.py": ["retrieve"],
    "aqi/mind/affordance.py": ["matching"],
    "aqi/mind/habits.py": ["check_due"],
    "aqi/mind/info.py": ["known_food", "known_bed"],
    "aqi/mind/learn_cmd.py": ["restorative"],
    "aqi/social/chat_summary.py": ["refresh_all"],
    "aqi/social/npc_ask.py": ["next_topics"],
}


def _src(rel):
    with open(os.path.join(MUD, rel), encoding="utf-8") as f:
        return f.read()


def test_the_eight_are_gone():
    for rel, names in GONE.items():
        src = _src(rel)
        for n in names:
            assert f"def {n}(" not in src, f"{rel} 里 {n} 应已删除"


def test_their_modules_still_import():
    """删一个函数不能让模块本身坏掉——这些模块都还有别的消费者。"""
    from aqi.memory import skills
    from aqi.mind import affordance, habits, info, learn_cmd
    from aqi.social import chat_summary, npc_ask
    assert callable(skills._all) and callable(skills.record)
    assert callable(affordance.for_room)
    assert callable(habits.stock)
    assert callable(chat_summary.get)
    assert callable(npc_ask.load)


def test_place_knowledge_still_reachable():
    """known_food/known_bed 只是封装，地点知识本身必须还在。"""
    from aqi.world import places
    assert callable(places.known)


def test_hybrid_retrieval_still_exists_in_store():
    """retrieve 只是 S.query 的封装；混合检索必须在 store 里还在。"""
    from aqi.core import store
    src = open(store.__file__, encoding="utf-8").read()
    assert "def query" in src
    assert "vec" in src, "向量项不该随 retrieve 一起消失"


def test_skills_still_feeds_competence_and_context():
    """skills._all() 有 4 个消费者（drives 的胜任感、context、experience、selfmodel）。

    照仓库既有做法临时替换 S.DB，不依赖 AQI_DATA 目录里有没有库文件。
    """
    from aqi.core import store as S
    from aqi.memory import skills
    old = S.DB
    fd, p = tempfile.mkstemp(prefix="aqi-r21-", suffix=".db")
    os.close(fd)
    S.DB = p
    try:
        # skills._all() 直接 sqlite3.connect(S.DB)，不经过 _conn()，不会自建表；
        # 先用 store 自己的 _conn() 把表建出来（它在 connect 时就 CREATE TABLE IF NOT EXISTS）。
        S._conn().close()
        rows = skills._all()
        assert isinstance(rows, list)
    finally:
        S.DB = old
        try:
            os.unlink(p)
        except OSError:
            pass


if __name__ == "__main__":
    test_the_eight_are_gone()
    test_their_modules_still_import()
    test_place_knowledge_still_reachable()
    test_hybrid_retrieval_still_exists_in_store()
    test_skills_still_feeds_competence_and_context()
    print("R#21 tests ok")
