import itertools
import unittest
from jev_label.core import fit_threshold, select

class ThresholdRegressions(unittest.TestCase):
    def test_sweep_matches_exhaustive_reference_including_ties(self):
        for scores in itertools.product((0,0.5,1), repeat=4):
            for labels in itertools.product((False,True),repeat=4):
                rows=[dict(probability=p,label=y) for p,y in zip(scores,labels)]
                expected=max(sorted(set(scores)),key=lambda t:sum((p>=t)==y for p,y in zip(scores,labels)))
                self.assertEqual(fit_threshold(rows),expected)

    def test_single_use_holdout_iterable_filters_every_row(self):
        rows=[dict(id=str(j),probability=0.5) for j in range(4)]
        self.assertEqual([x['id'] for x in select(rows,'uncertainty',4,holdout_ids=iter(['0','2']))],['1','3'])
