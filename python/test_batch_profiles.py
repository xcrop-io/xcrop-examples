import sqlite3
import unittest
from unittest.mock import Mock

from batch_profiles import refresh


class BatchTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.xc = Mock()
        self.batch = self.xc.users.batch
        self.user = dict(id="9123456789123456789", username="First", followers=8)
        self.batch.return_value = {"data": [self.user]}
        refresh(self.db, self.xc, ["First", "@first"])
        self.batch.assert_called_once_with(["first"])

    def rows(self):
        return self.db.execute("SELECT * FROM xcrop_profiles").fetchall()

    def test_rename_and_zero(self):
        self.batch.return_value = {"data": [dict(self.user, username="New", followers=0)]}
        refresh(self.db, self.xc, ["New"])
        self.assertEqual(self.rows(), [(self.user["id"], "New", 0)])

    def test_partial_refresh(self):
        meta = {"failed": ["first"], "not_found": ["gone"]}
        self.batch.return_value = {"data": [dict(id="2", username="B", followers=1)], "meta": meta}
        result = refresh(self.db, self.xc, ["First", "Gone", "B"])
        self.assertEqual(result, dict(saved=1, **meta))
        self.assertCountEqual(self.rows(), [(self.user["id"], "First", 8), ("2", "B", 1)])

    def test_rollback(self):
        self.batch.return_value = {"data": [dict(self.user, followers=9), {}]}
        with self.assertRaises(KeyError):
            refresh(self.db, self.xc, ["First", "Broken"])
        self.assertEqual(self.rows()[0][2], 8)

    def test_invalid_input(self):
        for names in [[], ["@@bad"], ["K"], list(map(str, range(101)))]:
            with self.assertRaises(ValueError):
                refresh(self.db, self.xc, names)
        self.assertEqual(self.batch.call_count, 1)
