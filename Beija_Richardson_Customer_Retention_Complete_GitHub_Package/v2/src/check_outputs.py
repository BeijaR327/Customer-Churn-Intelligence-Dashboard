from pathlib import Path
import json,sqlite3
import pandas as pd
import numpy as np
root=Path(__file__).resolve().parents[1]
m=json.loads((root/'outputs/metrics.json').read_text())
d=pd.read_csv(root/'outputs/heldout_scores.csv')
assert len(d)==m['split']['test']
assert sum(m['split'].values())==m['quality']['rows']
assert d.customer_key.is_unique and d.risk_probability.between(0,1).all()
assert d.priority_rank.tolist()==list(range(1,len(d)+1))
assert int(d.actual_churn.sum())==m['test_actual_churn']
assert int(d.head(m['top_decile']['count']).actual_churn.sum())==m['top_decile']['churners']
from sklearn.metrics import roc_auc_score
assert np.isclose(roc_auc_score(d.actual_churn,d.risk_probability),m['test']['roc_auc'])
with sqlite3.connect(root/'outputs/retention.sqlite') as con:
 assert con.execute('select sum(customer_count) from segment_summary').fetchone()[0]==len(d)
 assert con.execute('select count(*) from outreach_queue').fetchone()[0]==len(d)
assert '__PAYLOAD__' not in (root/'dashboard.html').read_text()
print('All output integrity checks passed.')
