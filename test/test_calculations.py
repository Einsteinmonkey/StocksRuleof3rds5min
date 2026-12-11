import unittest
from datetime import datetime, timezone
from calculate_rule_of_thirds import rule_of_thirds, closed_rows, sessions_for

class Tests(unittest.TestCase):
    def test_formula(self):
        self.assertEqual(rule_of_thirds(180,180.9),dict(range=.9,one_third=.3,level_1=180.3,level_2=180.6,level_3=180.9))
    def test_closed_and_regular_only(self):
        session=[dict(open='2026-12-11T14:30:00Z',close='2026-12-11T21:00:00Z')]
        raw=[dict(t='2026-12-11T'+t+'Z',o=10,h=13,l=10,c=12) for t in ['14:25:00','14:30:00','14:35:00','14:40:00','21:00:00']]
        rows=closed_rows(raw,session,datetime(2026,12,11,14,42,tzinfo=timezone.utc))
        self.assertEqual([r['open_time'] for r in rows],['2026-12-11T14:35:00Z','2026-12-11T14:30:00Z'])
        self.assertEqual(rows[0]['level_2'],12)
    def test_early_close(self):
        sessions=sessions_for(datetime(2026,11,27,15,tzinfo=timezone.utc))
        self.assertIn(dict(open='2026-11-27T14:30:00Z',close='2026-11-27T18:00:00Z'),sessions)
if __name__=='__main__': unittest.main()
