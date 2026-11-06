"""AQI-LIFE-20261102: real SQLite transactions, fake clock and paid HTTP only."""
import io
import json
import multiprocessing
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import budget
from aqi.core import llmcfg


def config(hard=1, wind=1):
    return {'model': 'cheap', 'deep_model': 'cheap', 'api': 'https://test.example/v1/chat/completions',
            'key': 'test-only', 'provider': 'chat_completions',
            'budget': {'target_cny': 0.5, 'wind_down_cny': wind, 'hard_cny': hard},
            'pricing': {'cheap': {'currency': 'CNY', 'input_per_million': 2,
                'cached_input_per_million': 0.2, 'output_per_million': 8,
                'input_token_limit': 100_000, 'output_token_limit': 100_000}}}


def reserve_worker(db, instance, ready, go, result):
    """走 Pipe 同步，不依赖 POSIX 共享内存（Android 宿主没有 /dev/shm）。"""
    budget.LEDGER, budget.INSTANCE = db, instance
    ready.send('ready')
    go.recv()
    try:
        result.send(('ok', budget.reserve(config(), 'cheap', 'worker', 62_500)))
    except budget.BudgetPaused:
        result.send(('paused', ''))


def crash_worker(db, instance, pipe):
    budget.LEDGER, budget.INSTANCE = db, instance
    rid = budget.reserve(config(), 'cheap', 'crash', 62_500)
    pipe.send(rid)
    pipe.close()
    os._exit(0)  # No settlement/finally: simulate a process lost after durable reserve.


class BudgetLedgerTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.db = self.root / 'store.db'
        sqlite3.connect(self.db).close()
        for name, value in [('LEDGER', str(self.db)), ('INSTANCE', str(self.root)),
                            ('LOG', str(self.root / 'tokens.jsonl'))]:
            p = patch.object(budget, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.cfg = config()
        budget.initialize_ledger()

    def reserve(self, tokens=1000, **kw):
        return budget.reserve(self.cfg, 'cheap', 'test', tokens, **kw)

    def rows(self):
        with sqlite3.connect(self.db) as c:
            c.row_factory = sqlite3.Row
            return [dict(r) for r in c.execute('SELECT * FROM budget_calls ORDER BY rowid')]

    def usage(self, inp=1000, hit=500, out=100):
        return {'prompt_tokens': inp, 'completion_tokens': out,
                'prompt_tokens_details': {'cached_tokens': hit}}

    def summary(self):
        return budget.ledger_summary(self.cfg)

    def test_reservation_settlement_exact_and_cached_usage(self):
        rid = self.reserve()
        self.assertEqual(self.summary()['held_nano'], 208_000_000)
        actual = budget.settle(rid, self.usage())
        self.assertEqual(actual, 1_900_000)
        self.assertEqual(self.summary()['held_nano'], 0)
        self.assertEqual(self.summary()['spent_nano'], actual)
        self.assertEqual(budget.ledger_usage(), {'in': 1000, 'hit': 500, 'out': 100, 'calls': 1})

    def test_nanoyuan_precision_rounds_up(self):
        rates = {k: '0.0000001' for k in ('input_per_million', 'cached_input_per_million', 'output_per_million')}
        self.assertEqual(budget._charge(rates, 1, 0, 0), 1)

    def test_receipt_is_idempotent_but_conflict_rejected(self):
        rid = self.reserve()
        first = budget.settle(rid, self.usage())
        self.assertEqual(budget.settle(rid, self.usage()), first)
        with self.assertRaises(budget.BudgetUnavailable):
            budget.settle(rid, self.usage(out=101))
        self.assertEqual(len(self.rows()), 1)
        self.assertEqual(self.summary()['spent_nano'], first)

    def test_price_snapshot_not_repriced(self):
        rid = self.reserve()
        self.cfg['pricing']['cheap']['output_per_million'] = 800
        self.assertEqual(budget.settle(rid, self.usage()), 1_900_000)

    def test_unknown_keeps_full_reservation_and_can_be_reconciled(self):
        rid = self.reserve()
        budget.mark_unknown(rid, 'timeout')
        self.assertEqual(self.summary()['held_nano'], 208_000_000)
        budget.settle(rid, self.usage())
        self.assertEqual(self.summary()['held_nano'], 0)

    def test_missing_bad_or_inconsistent_usage_never_refunds(self):
        for receipt in [None, {}, self.usage(inp=-1), self.usage(hit=1001),
                        self.usage(out=True), dict(self.usage(), prompt_cache_hit_tokens=0)]:
            rid = self.reserve()
            with self.assertRaises(budget.BudgetUnavailable):
                budget.settle(rid, receipt)
            self.assertEqual(self.rows()[-1]['state'], 'unknown')
            # Release only by a genuine test receipt, not by a timeout/clock.
            budget.settle(rid, self.usage())

    def test_declared_bound_violation_records_actual_and_persistently_blocks(self):
        rid = self.reserve()
        with self.assertRaises(budget.BudgetUnavailable):
            budget.settle(rid, self.usage(inp=100_001))
        self.assertEqual(self.rows()[0]['state'], 'settled')
        self.assertEqual(self.summary()['state'], 'fault')
        with self.assertRaises(budget.BudgetPaused):
            self.reserve()
        with patch.object(budget, '_now', return_value=datetime(2030, 1, 2, tzinfo=budget.TZ)):
            self.assertEqual(self.summary()['state'], 'fault')

    def test_hard_limit_persists_pause_and_initialization_does_not_reset(self):
        self.reserve(tokens=62_500)  # 0.7 yuan maximum.
        with self.assertRaises(budget.BudgetPaused):
            self.reserve(tokens=62_500)
        self.assertEqual(self.summary()['state'], 'budget_paused')
        budget.initialize_ledger()
        self.assertEqual(self.summary()['held_nano'], 700_000_000)
        with self.assertRaises(budget.BudgetPaused):
            self.reserve(tokens=1)

    def test_wind_down_preserves_finish_allowance(self):
        self.cfg = config(wind=0.6)
        self.reserve(tokens=37_500)  # 0.5
        with self.assertRaises(budget.BudgetPaused):
            self.reserve(tokens=1000)
        self.reserve(tokens=1000, purpose='finish')
        self.assertEqual(self.summary()['state'], 'wind_down')
        with self.assertRaises(budget.BudgetPaused):
            budget.preflight(self.cfg)

    def test_midnight_carries_unresolved_and_late_settlement_risk(self):
        before = datetime(2026, 12, 31, 23, 59, tzinfo=budget.TZ)
        after = datetime(2027, 1, 1, 0, 1, tzinfo=budget.TZ)
        with patch.object(budget, '_now', return_value=before):
            rid = self.reserve(tokens=62_500)
        with patch.object(budget, '_now', return_value=after):
            self.assertEqual(self.summary()['held_nano'], 700_000_000)
            budget.settle(rid, self.usage())
            s = self.summary()
            self.assertEqual(s['day'], '2027-01-01')
            self.assertEqual(s['spent_nano'], 0)
            self.assertEqual(s['carry_nano'], 1_900_000)
        with patch.object(budget, '_now', return_value=before):
            self.assertEqual(self.summary()['spent_nano'], 1_900_000)
        # Explicit UTC input must still select the Beijing accounting date.
        with patch.object(budget, '_config', return_value=self.cfg):
            utc_before = datetime(2026, 12, 31, 15, 59, tzinfo=timezone.utc)
            utc_after = datetime(2026, 12, 31, 16, 1, tzinfo=timezone.utc)
            self.assertEqual(budget.game_cost(now=utc_before), 0.0019)
            self.assertEqual(budget.game_cost(now=utc_after), 0)

    def test_missing_ledger_not_silently_recreated(self):
        self.db.unlink()
        with self.assertRaises(budget.BudgetUnavailable):
            self.reserve()
        self.assertFalse(self.db.exists())

    def test_corrupt_ledger_fails_closed(self):
        self.db.write_bytes(b'not a database')
        with self.assertRaises(budget.BudgetUnavailable):
            self.reserve()

    def test_storage_error_fails_closed(self):
        with patch.object(budget.sqlite3, 'connect', side_effect=sqlite3.OperationalError('locked')):
            with self.assertRaises(budget.BudgetUnavailable):
                self.reserve()
        self.assertEqual(self.rows(), [])

    def test_missing_tables_and_wrong_instance_fail_closed(self):
        with patch.object(budget, 'INSTANCE', str(self.root / 'other')):
            with self.assertRaises(budget.BudgetUnavailable):
                self.reserve()
        with sqlite3.connect(self.db) as c:
            c.execute('DROP TABLE budget_calls')
        with self.assertRaises(budget.BudgetUnavailable):
            self.reserve()

    def test_old_log_requires_migration(self):
        self.db.unlink()
        sqlite3.connect(self.db).close()
        Path(budget.LOG).write_text('{"in":1000}\n')
        with self.assertRaises(budget.BudgetUnavailable):
            budget.initialize_ledger()

    def test_config_errors_block_before_reserving(self):
        for field, value in [('input_per_million', 'NaN'), ('output_per_million', -1),
                             ('currency', 'USD'), ('input_token_limit', 0),
                             ('output_token_limit', True)]:
            self.cfg = config()
            self.cfg['pricing']['cheap'][field] = value
            with self.assertRaises(budget.BudgetUnavailable):
                self.reserve()
        self.cfg = config(hard=31)
        with self.assertRaises(budget.BudgetUnavailable):
            self.reserve()
        self.cfg = config()
        self.cfg['pricing'] = {}
        with self.assertRaises(budget.BudgetUnavailable):
            self.reserve()
        self.assertEqual(self.rows(), [])

    def test_two_processes_cannot_spend_same_balance(self):
        # 同步用 Pipe 而不是 Barrier/Queue：后者要 POSIX 共享内存，
        # Android 宿主没有 /dev/shm（见 DEV.md「已知环境局限」）。
        ctx = multiprocessing.get_context('spawn')
        workers = []
        for _ in range(2):
            ready = ctx.Pipe(duplex=False)   # (recv, send)
            go = ctx.Pipe(duplex=False)
            result = ctx.Pipe(duplex=False)
            child = ctx.Process(target=reserve_worker,
                                args=(str(self.db), str(self.root),
                                      ready[1], go[0], result[1]))
            child.start()
            ready[1].close(); go[0].close(); result[1].close()
            workers.append((child, ready[0], go[1], result[0]))
        for child, ready, _, _ in workers:
            self.assertTrue(ready.poll(10), 'worker did not become ready')
            self.assertEqual(ready.recv(), 'ready')
        for _, _, go, _ in workers:
            go.send('go')
        results = []
        for child, _, go, result in workers:
            self.assertTrue(result.poll(10), 'worker did not report a result')
            results.append(result.recv())
            go.close()
            result.close()
        for child, _, _, _ in workers:
            child.join(timeout=10)
            self.assertEqual(child.exitcode, 0)
        self.assertEqual(sorted(x[0] for x in results), ['ok', 'paused'])
        self.assertEqual(self.summary()['held_nano'], 700_000_000)

    def test_process_crash_after_reserve_preserves_liability(self):
        ctx = multiprocessing.get_context('spawn')
        recv, send = ctx.Pipe(duplex=False)
        child = ctx.Process(target=crash_worker, args=(str(self.db), str(self.root), send))
        child.start()
        send.close()
        self.assertTrue(recv.poll(10))  # Wait for committed reservation event, not a timer.
        rid = recv.recv()
        child.join(timeout=10)
        self.assertEqual(child.exitcode, 0)
        self.assertEqual(self.rows()[0]['id'], rid)
        self.assertEqual(self.summary()['held_nano'], 700_000_000)
        recv.close()

    def response(self, usage=None, content='ok'):
        return io.BytesIO(json.dumps({'usage': self.usage() if usage is None else usage,
                         'choices': [{'message': {'content': content}}]}).encode())

    def gateway(self, responses, **kw):
        with patch.object(llmcfg, 'INSTANCE', str(self.root)), \
             patch.object(llmcfg, 'creds', return_value=self.cfg), \
             patch.object(llmcfg, 'USAGE', str(self.root / 'display.jsonl')), \
             patch.object(llmcfg.urllib.request, 'urlopen', side_effect=responses) as network, \
             patch.object(llmcfg.time, 'sleep'):
            return llmcfg.chat([], max_tokens=1000, **kw), network

    def test_network_only_after_reservation_commit(self):
        def server(*args, **kwargs):
            self.assertEqual(self.rows()[0]['state'], 'reserved')
            return self.response()
        self.gateway(server)
        self.assertEqual(self.rows()[0]['state'], 'settled')

    def test_retry_reserves_each_attempt_and_logs_once(self):
        self.gateway([TimeoutError(), self.response()], retries=2)
        self.assertEqual([r['state'] for r in self.rows()], ['unknown', 'settled'])
        self.assertEqual(self.summary()['held_nano'], 208_000_000)
        self.assertEqual(len((self.root / 'display.jsonl').read_text().splitlines()), 1)

    def test_invalid_output_still_pays_and_retry_gets_own_reservation(self):
        self.gateway([self.response(content=None), self.response()], retries=2)
        self.assertEqual([r['state'] for r in self.rows()], ['settled', 'settled'])
        self.assertEqual(self.summary()['spent_nano'], 3_800_000)

    def test_missing_usage_stops_retry_but_holds_funds(self):
        with self.assertRaises(budget.BudgetUnavailable):
            self.gateway([self.response(usage={}), AssertionError('must not retry')], retries=2)
        self.assertEqual(self.rows()[0]['state'], 'unknown')
        self.assertEqual(len(self.rows()), 1)

    def test_settlement_failure_never_retries_network_or_releases_reservation(self):
        with patch.object(budget, 'settle', side_effect=budget.BudgetUnavailable('disk full')):
            with self.assertRaises(budget.BudgetUnavailable):
                self.gateway([self.response(), AssertionError('must not retry')], retries=2)
        self.assertEqual(self.rows()[0]['state'], 'reserved')
        self.assertEqual(self.summary()['held_nano'], 208_000_000)

    def test_diagnostic_log_failure_does_not_erase_payment(self):
        with patch.object(llmcfg.os, 'makedirs', side_effect=PermissionError()):
            self.gateway([self.response()])
        self.assertEqual(self.summary()['spent_nano'], 1_900_000)

    def test_new_instance_totals_do_not_reprice_or_double_count_jsonl(self):
        budget.settle(self.reserve(), self.usage())
        Path(budget.LOG).write_text(json.dumps({'t': budget._now().strftime('%m-%d %H:%M'),
                                              'in': 99_999_999, 'out': 99_999_999}) + '\n')
        with patch.object(budget, '_config', return_value=self.cfg):
            self.assertEqual(budget.game_cost(), 0.0019)
            self.assertEqual(budget.total()[3], 0.0019)

    def test_fixed_clock_total_keeps_ledger_day_and_usage_together(self):
        at = datetime(2030, 1, 1, 16, tzinfo=timezone.utc)  # Beijing Jan 2
        other = datetime(2030, 1, 1, 15, tzinfo=timezone.utc)
        with patch.object(budget, '_now', return_value=other.astimezone(budget.TZ)):
            budget.settle(self.reserve(), self.usage(inp=2000))
        with patch.object(budget, '_now', return_value=at.astimezone(budget.TZ)):
            budget.settle(self.reserve(), self.usage())
        Path(budget.LOG).write_text(json.dumps({'t': '01-02 00:00', 'in': 99999999}) + '\n')
        with patch.object(budget, '_config', return_value=self.cfg):
            g, c, d, spent = budget.total(now=at)
        self.assertEqual(g, {'in': 1000, 'hit': 500, 'out': 100, 'calls': 1})
        self.assertEqual(c, {'in': 0, 'hit': 0, 'out': 0, 'calls': 0})
        self.assertEqual(d, c)
        self.assertEqual(spent, 0.0019)

    def test_fixed_clock_total_does_not_fallback_to_diagnostic_log(self):
        self.db.write_bytes(b'not a sqlite database')
        with patch.object(budget, '_config', return_value=self.cfg):
            with self.assertRaises(budget.BudgetUnavailable):
                budget.total(now=datetime(2030, 1, 2, tzinfo=budget.TZ))

    def test_no_network_when_price_or_ledger_missing(self):
        with patch.object(llmcfg, 'INSTANCE', str(self.root)), \
             patch.object(llmcfg, 'creds', return_value=self.cfg), \
             patch.object(llmcfg.urllib.request, 'urlopen') as network:
            self.cfg['pricing'] = {}
            with self.assertRaises(budget.BudgetUnavailable):
                llmcfg.chat([])
            self.cfg.update(pricing=config()['pricing'])
            self.db.unlink()
            with self.assertRaises(budget.BudgetUnavailable):
                llmcfg.chat([])
            network.assert_not_called()

    def test_cli_gate_does_not_start_brain_on_accounting_failure(self):
        from aqi2 import cli_brain, cli
        from aqi.core import presence
        with patch.object(cli_brain, 'INSTANCE', str(self.root)), \
             patch.object(presence, 'LIFECYCLE', str(self.root / 'lifecycle.json')), \
             patch.object(cli, 'control', return_value={'cleanup': {'socket_closed': True}}) as control, \
             patch.object(llmcfg, 'creds', return_value=self.cfg), \
             patch.object(budget, 'preflight', side_effect=budget.BudgetUnavailable('unreadable')), \
             patch.object(cli_brain.brain, 'main') as brain:
            self.assertEqual(cli_brain.run(1), 4)  # Accounting failure is not a normal budget pause.
            brain.assert_not_called()
            self.assertEqual(presence.lifecycle_read()['reason'], 'budget_fault')
            self.assertEqual([call.args[0] for call in control.call_args_list], ['pause'])


if __name__ == '__main__':
    unittest.main()
