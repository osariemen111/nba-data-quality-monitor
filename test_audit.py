import unittest
import pandas as pd
from audit import audit

def fixture():
    s=pd.DataFrame({'game_id':[1,2,3], 'game_date':['2026-11-19']*3,'status_type_completed':[True,True,False],'home_score':[99,80,0],'away_score':[102,70,0]})
    p=pd.DataFrame({'game_id':['1.0','1'],'id':['10','11'],'game_date':['2026-11-19']*2,'game_play_number':[1,2],'scoring_play':[True,False],'athlete_id_1':[12,None],'athlete_name_1':['Player',None],'team_id':[7,None],'home_score':[2,97],'away_score':[0,102],'possession_number':[1,None]})
    return s,p

def metrics(r): return r['report'].set_index('Quality test')
class Tests(unittest.TestCase):
    def test_mismatch_and_missing(self):
        s,p=fixture(); r=audit(s,p); m=metrics(r)
        self.assertEqual(m.loc['Game coverage','Issues found'],1)
        self.assertEqual(m.loc['Final score consistency','Issues found'],1)
        self.assertEqual(m.loc['Final score consistency','Records checked'],1)
        self.assertEqual(m.loc['Final score availability','Issues found'],1)
        self.assertEqual(r['games'].iloc[0].home_difference,2)
    def test_duplicate_and_invalid_ids(self):
        s,p=fixture(); p=pd.concat([p,p.iloc[[0]],p.iloc[[0]].assign(id=' ')],ignore_index=True); m=metrics(audit(s,p))
        self.assertEqual(m.loc['Event uniqueness','Issues found'],1)
        self.assertEqual(m.loc['Event ID completeness','Issues found'],1)
        self.assertEqual(m.loc['Final score consistency','Status'],'No data')
    def test_empty(self):
        s,p=fixture(); m=metrics(audit(s.iloc[:0],p.iloc[:0])); self.assertTrue(m.Status.eq('No data').all())
    def test_missing_schema(self):
        s,p=fixture(); self.assertRaises(ValueError,audit,s,p.drop(columns='id'))
    def test_historical_without_possession(self):
        s,p=fixture(); m=metrics(audit(s,p.drop(columns='possession_number')))
        self.assertEqual(m.loc['Scoring possession completeness','Status'],'Unavailable')
        self.assertTrue(pd.isna(m.loc['Scoring possession completeness','Pass rate (%)']))
        self.assertTrue(pd.isna(m.loc['Scoring possession completeness','Issues found']))
        self.assertEqual(m.loc['Scoring field completeness','Status'],'Passed')
        self.assertEqual(m.loc['Final score consistency','Issues found'],1)
    def test_present_but_missing_possession(self):
        s,p=fixture(); p.loc[0,'possession_number']=None; m=metrics(audit(s,p))
        self.assertEqual(m.loc['Scoring possession completeness','Issues found'],1)
        self.assertEqual(m.loc['Scoring possession completeness','Status'],'Issue detected')
        self.assertEqual(m.loc['Scoring field completeness','Status'],'Passed')
    def test_no_mutation(self):
        s,p=fixture(); before=p.copy(); audit(s,p); pd.testing.assert_frame_equal(before,p)
    def test_missing_scoring_field(self):
        s,p=fixture(); p.loc[0,'athlete_name_1']=''; m=metrics(audit(s,p)); self.assertEqual(m.loc['Scoring field completeness','Issues found'],1)
    def test_duplicate_schedule(self):
        s,p=fixture(); s=pd.concat([s,s.iloc[[0]]]); m=metrics(audit(s,p)); self.assertEqual(m.loc['Completed schedule ID uniqueness','Issues found'],1); self.assertEqual(m.loc['Final score consistency','Status'],'No data')
if __name__=='__main__': unittest.main()
