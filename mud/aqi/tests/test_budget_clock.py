"""Upstream fixed-clock API: all totals select the same Beijing calendar day."""
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import budget


class BudgetClockTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.at = datetime(2026, 10, 30, 16, tzinfo=timezone.utc)  # Beijing 10-31 00:00
        rows = [
            {'t': '10-31 00:00', 'side': 'game', 'in': 1000, 'hit': 500, 'out': 100},
            {'t': '10-31 12:00', 'side': 'chat', 'in': 2000, 'hit': 0, 'out': 200},
            {'t': '10-30 10:00', 'side': 'game', 'in': 999999},
            {'t': '11-01 00:00', 'side': 'chat', 'in': 999999},
        ]
        log, dsh, db = root / 'tokens.jsonl', root / 'dsh.jsonl', root / 'chat.db'
        log.write_text(''.join(json.dumps(r) + '\n' for r in rows))
        dsh.write_text(json.dumps({'t': '10-31 00:00', 'in': 3000, 'hit': 1000,
                                   'out': 300}) + '\n' +
                       json.dumps({'t': '10-30 23:59', 'in': 999999}) + '\n')
        with sqlite3.connect(db) as c:
            c.execute('CREATE TABLE provider_stats (token_input_other, token_input_cached, '
                      'token_output, start_time)')
            for offset in (-1, 0, 86400):
                c.execute('INSERT INTO provider_stats VALUES (2000,2000,400,?)',
                          (self.at.timestamp() + offset,))
        for name, value in [('INSTANCE', ''), ('LOG', str(log)), ('DSH_LOG', str(dsh)),
                            ('CHAT_DB', str(db))]:
            p = patch.object(budget, name, value)
            p.start()
            self.addCleanup(p.stop)

    def check_total(self, result):
        g, c, d, spent = result
        self.assertEqual(g, {'in': 1000, 'hit': 500, 'out': 100, 'calls': 1})
        self.assertEqual(c, {'in': 6000, 'hit': 2000, 'out': 600, 'calls': 2})
        self.assertEqual(d, {'in': 3000, 'hit': 1000, 'out': 300, 'calls': 1})
        self.assertAlmostEqual(spent, 0.01057)

    def test_explicit_clock_selects_same_day_for_usage_and_cost(self):
        self.check_total(budget.total(now=self.at))

    def test_individual_usage_and_cost_apis_normalize_beijing_day(self):
        self.assertEqual(budget.game_usage(now=self.at)['in'], 1000)
        self.assertEqual(budget.chat_usage(now=self.at)['in'], 6000)
        self.assertEqual(budget.dsh_usage(now=self.at)['in'], 3000)
        self.assertAlmostEqual(budget.game_cost(now=self.at), 0.00091)
        self.assertAlmostEqual(budget.chat_cost(now=self.at), 0.00644)
        self.assertAlmostEqual(budget.dsh_cost(now=self.at), 0.00322)

    def test_default_total_captures_clock_once_at_midnight(self):
        previous = datetime(2026, 10, 30, 15, 59, 59, tzinfo=timezone.utc)
        with patch.object(budget, '_now', side_effect=[self.at, previous]) as clock:
            self.check_total(budget.total())
        self.assertEqual(clock.call_count, 1)


if __name__ == '__main__':
    unittest.main()
