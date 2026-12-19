"""Reproducible credit-card churn evaluation; original project retained separately."""
from pathlib import Path
import hashlib,json,sqlite3
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder,StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier,GradientBoostingClassifier
from sklearn.metrics import (roc_auc_score,average_precision_score,precision_score,recall_score,
 f1_score,brier_score_loss,confusion_matrix,precision_recall_curve)
from sklearn.calibration import calibration_curve
from sklearn.inspection import permutation_importance
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs'
DATA=ROOT.parent/'customer_data.csv'
SEED=42
# Behavioral account features only; demographic characteristics not used for scoring.
FEATURES=['Card_Category','Months_on_book','Total_Relationship_Count','Months_Inactive_12_mon',
 'Contacts_Count_12_mon','Credit_Limit','Total_Revolving_Bal','Avg_Open_To_Buy',
 'Total_Amt_Chng_Q4_Q1','Total_Trans_Amt','Total_Trans_Ct','Total_Ct_Chng_Q4_Q1','Avg_Utilization_Ratio']
def metrics(y,p,t):
 z=p>=t
 return dict(roc_auc=roc_auc_score(y,p),average_precision=average_precision_score(y,p),
  precision=precision_score(y,z,zero_division=0),recall=recall_score(y,z,zero_division=0),
  f1=f1_score(y,z,zero_division=0),brier=brier_score_loss(y,p),confusion=confusion_matrix(y,z,labels=[0,1]).tolist())
def prep():
 return ColumnTransformer([('num',make_pipeline(SimpleImputer(strategy='median'),StandardScaler()),FEATURES[1:]),
 ('cat',make_pipeline(SimpleImputer(strategy='most_frequent'),OneHotEncoder(handle_unknown='ignore',sparse_output=False)),FEATURES[:1])])
def main():
 OUT.mkdir(exist_ok=True)
 d=pd.read_csv(DATA)
 assert d.CLIENTNUM.is_unique and d.CLIENTNUM.notna().all()
 assert set(d.Attrition_Flag)=={'Existing Customer','Attrited Customer'}
 assert set(FEATURES)<=set(d)
 y=d.Attrition_Flag.eq('Attrited Customer').astype(int)
 X=d[FEATURES]
 train,rest=train_test_split(np.arange(len(d)),test_size=.4,stratify=y,random_state=SEED)
 val,test=train_test_split(rest,test_size=.5,stratify=y.iloc[rest],random_state=SEED)
 assert len(set(train)&set(val))==len(set(train)&set(test))==len(set(val)&set(test))==0
 models={'Logistic regression':LogisticRegression(max_iter=1000),
 'Random forest':RandomForestClassifier(n_estimators=180,min_samples_leaf=3,random_state=SEED,n_jobs=2),
 'Gradient boosting':GradientBoostingClassifier(n_estimators=160,max_depth=3,learning_rate=.08,random_state=SEED)}
 runs=[]; fitted={}
 for name,model in models.items():
  pipe=make_pipeline(prep(),model);pipe.fit(X.iloc[train],y.iloc[train])
  p=pipe.predict_proba(X.iloc[val])[:,1]; fitted[name]=(pipe,p)
  runs.append({'model':name,**metrics(y.iloc[val],p,.5)})
 winner=max(runs,key=lambda r:r['average_precision'])['model']
 pipe,p=fitted[winner]
 prec,rec,thresholds=precision_recall_curve(y.iloc[val],p)
 f=2*prec[:-1]*rec[:-1]/np.maximum(prec[:-1]+rec[:-1],1e-12)
 threshold=float(thresholds[np.argmax(f)])
 probs=pipe.predict_proba(X.iloc[test])[:,1]; actual=y.iloc[test].to_numpy()
 result=metrics(actual,probs,threshold)
 imp=permutation_importance(pipe,X.iloc[test],actual,n_repeats=3,scoring='average_precision',random_state=SEED,n_jobs=2)
 features=[{'feature':k,'importance':float(v)} for k,v in sorted(zip(FEATURES,imp.importances_mean),key=lambda x:-x[1])]
 frac,pos=calibration_curve(actual,probs,n_bins=8,strategy='quantile')
 rows=pd.DataFrame({'customer_key':[f'TEST-{i+1:04d}' for i in range(len(test))],
 'card_category':d.iloc[test].Card_Category.values,'months_on_book':d.iloc[test].Months_on_book.values,
 'transaction_count':d.iloc[test].Total_Trans_Ct.values,'transaction_amount':d.iloc[test].Total_Trans_Amt.values,
 'months_inactive':d.iloc[test].Months_Inactive_12_mon.values,'actual_churn':actual,'risk_probability':probs})
 rows['priority_rank']=rows.risk_probability.rank(method='first',ascending=False).astype(int)
 rows['risk_band']=pd.cut(rows.risk_probability,[-1,.2,.5,1],labels=['Low','Moderate','High']).astype(str)
 rows=rows.sort_values('priority_rank')
 rows.to_csv(OUT/'heldout_scores.csv',index=False)
 pd.DataFrame(runs).drop(columns=['confusion']).to_csv(OUT/'validation_models.csv',index=False)
 pd.DataFrame(features).to_csv(OUT/'feature_importance.csv',index=False)
 quality={'rows':len(d),'columns':len(d.columns),'missing_cells':int(d.isna().sum().sum()),'duplicate_customer_ids':int(d.CLIENTNUM.duplicated().sum()),
 'dataset_sha256':hashlib.sha256(DATA.read_bytes()).hexdigest()}
 n=int(np.ceil(len(rows)*.1)); top=rows.head(n)
 result_obj={'quality':quality,'population_churn':int(y.sum()),'population_rate':float(y.mean()),
 'split':{'train':len(train),'validation':len(val),'test':len(test)},'validation':runs,'champion':winner,'threshold':threshold,
 'test':result,'test_actual_churn':int(actual.sum()),'top_decile':{'count':n,'churners':int(top.actual_churn.sum()),'capture':float(top.actual_churn.sum()/actual.sum()),'lift':float(top.actual_churn.mean()/actual.mean())},
 'features':features,'calibration':[{'predicted':float(a),'observed':float(b)} for a,b in zip(pos,frac)]}
 (OUT/'metrics.json').write_text(json.dumps(result_obj,indent=2))
 with sqlite3.connect(OUT/'retention.sqlite') as con:
  rows.to_sql('heldout_scores',con,index=False,if_exists='replace')
  con.executescript((ROOT/'sql/views.sql').read_text())
  pd.read_sql('SELECT * FROM segment_summary',con).to_csv(OUT/'segment_summary.csv',index=False)
 print(json.dumps(result_obj,indent=2))
if __name__=='__main__':main()
