"""Generate an editable Tableau workbook from aggregate, verified v2 outputs."""
from pathlib import Path
import csv, json, math, uuid, zipfile, copy
import xml.etree.ElementTree as E
import pandas as pd
ROOT=Path(__file__).resolve().parent
OUT=ROOT.parent.parent/'Retention_Intelligence_v2'/'outputs'
D=ROOT/'Data'; D.mkdir(exist_ok=True)
m=json.loads((OUT/'metrics.json').read_text())
scores=pd.read_csv(OUT/'heldout_scores.csv').sort_values('priority_rank')
# Small, de-identified aggregate exports; no original client identifiers.
segments=scores.groupby('risk_band',observed=True).actual_churn.agg(['size','sum','mean']).reset_index()
segments.columns=['risk_band','accounts','churners','churn_rate']
segments['churn_rate']*=100
segments['risk_band']=segments.risk_band.map({'High':'1 High','Moderate':'2 Moderate','Low':'3 Low'})
segments.to_csv(D/'risk_bands.csv',index=False)
cards=scores.groupby('card_category').actual_churn.agg(['size','sum','mean']).reset_index()
cards.columns=['card_category','accounts','churners','churn_rate'];cards['churn_rate']*=100
cards.to_csv(D/'card_segments.csv',index=False)
capture=[]
for pct in [0,5,10,15,20,25,30,40,50,60,70,80,90,100]:
 n=math.ceil(len(scores)*pct/100); hits=int(scores.head(n).actual_churn.sum())
 capture.append({'capacity_label':f'{pct:03d}%','capacity_percent':pct,'contacts':n,'capture_percent':100*hits/scores.actual_churn.sum(),'random_capture_percent':100*n/len(scores)})
pd.DataFrame(capture).to_csv(D/'targeting.csv',index=False)
models=pd.read_csv(OUT/'validation_models.csv')[['model','roc_auc','average_precision']]
models.to_csv(D/'models.csv',index=False)
features=pd.read_csv(OUT/'feature_importance.csv').head(8)
features['feature']=features.feature.str.replace('_',' ',regex=False)
features.to_csv(D/'drivers.csv',index=False)
cal=pd.DataFrame(m['calibration']);cal['bin']=[str(i) for i in range(1,len(cal)+1)];cal.to_csv(D/'calibration.csv',index=False)
# Dataset name, columns: caption, datatype, role.
sources={
 'risk':('Risk bands','risk_bands.csv',{'risk_band':('Risk band','string','dimension'),'accounts':('Accounts','integer','measure'),'churners':('Observed churners','integer','measure'),'churn_rate':('Observed churn (%)','real','measure')}),
 'cards':('Card segments','card_segments.csv',{'card_category':('Card category','string','dimension'),'accounts':('Accounts','integer','measure'),'churners':('Observed churners','integer','measure'),'churn_rate':('Observed churn (%)','real','measure')}),
 'target':('Cumulative targeting','targeting.csv',{'capacity_label':('Capacity point','string','dimension'),'capacity_percent':('Outreach capacity (%)','integer','measure'),'contacts':('Accounts contacted','integer','measure'),'capture_percent':('Observed churners captured (%)','real','measure'),'random_capture_percent':('Random targeting expectation (%)','real','measure')}),
 'models':('Validation models','models.csv',{'model':('Candidate model','string','dimension'),'roc_auc':('ROC-AUC','real','measure'),'average_precision':('Average precision','real','measure')}),
 'drivers':('Held-out permutation importance','drivers.csv',{'feature':('Account feature','string','dimension'),'importance':('Drop in average precision','real','measure')}),
 'cal':('Held-out calibration','calibration.csv',{'bin':('Equal-frequency bin','string','dimension'),'predicted':('Mean model score','real','measure'),'observed':('Observed attrition proportion','real','measure')})
}
def sub(p,tag,txt=None,**attrs):
 node=E.SubElement(p,tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})
 if txt is not None: node.text=str(txt)
 return node
def uid(p):sub(p,'simple-id',uuid='{'+str(uuid.uuid4()).upper()+'}')
def dsname(k):return 'federated.retention_'+k
def col(k,field):
 cap,dtype,role=sources[k][2][field]
 return E.Element('column',{'caption':cap,'datatype':dtype,'name':'['+field+']','role':role,'type':'nominal' if role=='dimension' else 'quantitative'})
def instance(k,f,agg):
 dim=sources[k][2][f][2]=='dimension'
 return f'[{agg.lower()}:{f}:{"nk" if dim else "qk"}]'
def ref(k,f,agg):return '['+dsname(k)+'].'+instance(k,f,agg)
w=E.Element('workbook',{'original-version':'18.1','version':'18.1','source-platform':'win','xmlns:user':'http://www.tableausoftware.com/xml/user'})
sub(w,'preferences'); dsroot=sub(w,'datasources')
for key,(caption,file,fields) in sources.items():
 ds=sub(dsroot,'datasource',caption=caption,inline='true',name=dsname(key),version='18.1')
 c=sub(ds,'connection',**{'class':'federated'}); nc=sub(c,'named-connections')
 conn='textscan.retention_'+key; node=sub(nc,'named-connection',caption=caption,name=conn)
 sub(node,'connection',**{'class':'textscan','directory':'Data','filename':file,'password':'','server':''})
 rel=sub(c,'relation',connection=conn,name=file,table='['+file.replace('.csv','#csv')+']',type='table')
 columns=sub(rel,'columns',character_set='UTF-8',header='yes',locale='en_US',separator=',')
 md=sub(c,'metadata-records')
 for i,(f,(cap,dt,role)) in enumerate(fields.items()):
  sub(columns,'column',datatype=dt,name=f,ordinal=i)
  r=sub(md,'metadata-record',**{'class':'column'})
  for tag,value in [('remote-name',f),('remote-type',{'string':129,'integer':20,'real':5}[dt]),('local-name','['+f+']'),('parent-name','['+file+']'),('remote-alias',f),('ordinal',i),('local-type',dt),('aggregation','Count' if role=='dimension' else 'Sum'),('contains-null','false')]:sub(r,tag,value)
 sub(ds,'aliases',enabled='yes')
 for f in fields:ds.append(col(key,f))
 sub(ds,'layout',dim_ordering='alphabetic',measure_ordering='alphabetic',show_structure='true')
works=sub(w,'worksheets')
sheets=[]
def sheet(name,k,row,colf,mark='Bar',color='#238579',sort=False,detail=None):
 # row and colf are (field, derivation); x-y references use fully qualified instances.
 sh=sub(works,'worksheet',name=name);sheets.append(name)
 layout=sub(sh,'layout-options');title=sub(layout,'title');ft=sub(title,'formatted-text');sub(ft,'run',name,bold='true',fontcolor='#20383e',fontsize=13)
 table=sub(sh,'table'); view=sub(table,'view'); dslist=sub(view,'datasources')
 sub(dslist,'datasource',caption=sources[k][0],name=dsname(k))
 dep=sub(view,'datasource-dependencies',datasource=dsname(k))
 for f,agg in dict.fromkeys([row,colf]+([detail] if detail else [])):
  dep.append(col(k,f))
  sub(dep,'column-instance',column='['+f+']',derivation=agg,name=instance(k,f,agg),pivot='key' if sources[k][2][f][2]=='dimension' else 'key',type='nominal' if sources[k][2][f][2]=='dimension' else 'quantitative')
 if sort:
  sorts=sub(view,'shelf-sorts');sub(sorts,'shelf-sort-v2',dimension_to_sort=ref(k,*row),direction='DESC',is_on_innermost_dimension='true',measure_to_sort_by=ref(k,*colf),shelf='rows')
 sub(view,'aggregation',value='true');sub(table,'style')
 panes=sub(table,'panes');pane=sub(panes,'pane',selection_relaxation_option='selection-relaxation-allow')
 v=sub(pane,'view');sub(v,'breakdown',value='auto');sub(pane,'mark',**{'class':mark})
 if detail:
  enc=sub(pane,'encodings');sub(enc,'lod',column=ref(k,*detail))
 style=sub(pane,'style');rule=sub(style,'style-rule',element='mark');sub(rule,'format',attr='mark-color',value=color)
 sub(table,'rows',ref(k,*row));sub(table,'cols',ref(k,*colf));uid(sh)
sheet('Risk band volume','risk',('risk_band','None'),('accounts','Sum'))
sheet('Observed churn by risk band (%)','risk',('risk_band','None'),('churn_rate','Avg'))
sheet('Card segment attrition (%)','cards',('card_category','None'),('churn_rate','Avg'),sort=True)
sheet('Card segment volume','cards',('card_category','None'),('accounts','Sum'),sort=True)
sheet('Cumulative churner capture (%)','target',('capture_percent','Avg'),('capacity_percent','Avg'),'Line','#1b7368',detail=('capacity_label','None'))
sheet('Validation average precision','models',('model','None'),('average_precision','Avg'),sort=True)
sheet('Validation ROC-AUC','models',('model','None'),('roc_auc','Avg'),sort=True)
sheet('Top prediction drivers','drivers',('feature','None'),('importance','Avg'),sort=True)
sheet('Calibration | observed vs score','cal',('observed','Avg'),('predicted','Avg'),'Circle','#226a87',detail=('bin','None'))
dashroot=sub(w,'dashboards')
def dash(name,header,kpi,charts,note):
 dash=sub(dashroot,'dashboard',name=name);sub(dash,'style');sub(dash,'size',maxheight=850,maxwidth=1280,minheight=850,minwidth=1280)
 zones=sub(dash,'zones');base=sub(zones,'zone',h=100000,id=1,type_v2='layout-basic',w=100000,x=0,y=0)
 def textzone(id,x,y,width,height,text,size,color,bg=None):
  z=sub(base,'zone',forceUpdate='true',h=height,id=id,type_v2='text',w=width,x=x,y=y)
  ft=sub(z,'formatted-text');sub(ft,'run',text,bold='true' if size>=18 else 'false',fontname='Arial',fontsize=size,fontcolor=color)
  s=sub(z,'zone-style');sub(s,'format',attr='margin',value='6')
  if bg:sub(s,'format',attr='background-color',value=bg)
 textzone(2,1000,1000,98000,8000,header,23,'#193a42')
 textzone(3,1000,9500,98000,9500,kpi,15,'#146f61')
 for i,chart in enumerate(charts):
  x=1000+(i%2)*49000;y=20000+(i//2)*34000
  z=sub(base,'zone',h=33000,id=i+4,name=chart,w=48000,x=x,y=y)
  s=sub(z,'zone-style');sub(s,'format',attr='margin',value='6')
 textzone(20,1000,88500,98000,10500,note,10,'#52676b')
 uid(dash)
dash('Retention overview','CUSTOMER RETENTION INTELLIGENCE | Beija Richardson','10,127 source accounts   |   16.1% observed attrition   |   2,026 held-out accounts   |   61.3% top-decile capture',
 ['Risk band volume','Observed churn by risk band (%)','Card segment volume','Card segment attrition (%)'],
 'Scope: retrospective held-out credit-card data; no real sports CRM data. Rates are observed churn within each segment. Risk bands: low ≤20%, moderate >20–50%, high >50%.')
dash('Targeting and model evidence','RETENTION TARGETING & MODEL EVIDENCE','Gradient boosting   |   Test ROC-AUC 0.990   |   Average precision 0.955   |   Recall 87.4%   |   Top-decile lift 6.12×',
 ['Cumulative churner capture (%)','Validation average precision','Top prediction drivers','Calibration | observed vs score'],
 'Model chosen using validation average precision; final metrics on disjoint test records. Cumulative capture is retrospective, not measured campaign uplift. Feature importance is not causal.')
windows=sub(w,'windows',source_height=30)
for name in sheets:
 win=sub(windows,'window',**{'class':'worksheet','name':name});v=sub(win,'viewpoint');sub(v,'zoom',type='entire-view')
for i,name in enumerate(['Retention overview','Targeting and model evidence']):
 win=sub(windows,'window',**{'class':'dashboard','name':name,**({'maximized':'true'} if i==0 else {})});sub(win,'viewpoint')
E.indent(w,'  ')
twb=ROOT/'Beija_Richardson_Retention_Intelligence.twb'
E.ElementTree(w).write(twb,encoding='utf-8',xml_declaration=True)
print(twb)
# Validate data references, charts, physical connection names, and dashboard zones.
tree=E.parse(twb)
dsmap={x.get('name'):x for x in tree.findall('./datasources/datasource')}
for node in dsmap.values():
 con=node.find('./connection/named-connections/named-connection/connection')
 f=ROOT/con.get('directory')/con.get('filename'); assert f.exists()
 with f.open() as stream: cols=next(csv.reader(stream))
 assert set(cols)=={a.get('name') for a in node.findall('./connection/relation/columns/column')}
for sh in tree.findall('./worksheets/worksheet'):
 dep=sh.find('./table/view/datasource-dependencies')
 instances={c.get('name') for c in dep.findall('column-instance')}
 assert dep.get('datasource') in dsmap
 for shelf in ('rows','cols'):
  val=sh.find('./table/'+shelf).text; assert val.split('].',1)[1] in instances
for z in tree.findall('.//dashboards/dashboard/zones//zone'):
 if z.get('name'): assert z.get('name') in sheets
assert len(tree.findall('./windows/window'))==len(sheets)+2
assert int(segments.accounts.sum())==m['split']['test']
assert int(segments.churners.sum())==m['test_actual_churn']
assert capture[2]['capture_percent']==100*m['top_decile']['churners']/m['test_actual_churn']
print('Workbook structure, shelf references, source schemas and analytical totals verified.')
