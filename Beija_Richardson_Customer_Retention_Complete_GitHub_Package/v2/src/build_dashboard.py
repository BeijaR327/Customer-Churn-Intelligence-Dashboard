from pathlib import Path
import json
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
m=json.loads((ROOT/'outputs/metrics.json').read_text())
d=pd.read_csv(ROOT/'outputs/heldout_scores.csv')
# No original IDs, raw demographic data, or full account amounts are embedded.
payload={'metrics':m,'rows':d[['customer_key','card_category','risk_probability','actual_churn','transaction_count','months_inactive']].to_dict('records')}
template=(ROOT/'src/dashboard_template.html').read_text()
(ROOT/'dashboard.html').write_text(template.replace('__PAYLOAD__',json.dumps(payload).replace('</','<\\/')))
