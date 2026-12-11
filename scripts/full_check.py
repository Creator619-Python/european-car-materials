import pandas as pd, json, numpy as np
D=json.load(open('site/data.json')); Y=D['years']
SEG={"0000":"Standard car","0101":"A","0102":"B","0103":"C","0104":"D","0105":"E","0106":"F","0201":"JA","0202":"JB","0203":"JC","0204":"JD","0205":"JE","0206":"JF"}
MAP=[("mild","materialKeyLevel4","mildSteel"),("hss","materialKeyLevel4","HSS"),("ahss","materialKeyLevel4","AHSS"),("uhss","materialKeyLevel4","UHSS"),("castiron","materialKeyLevel3","castIron"),("alcast","materialKeyLevel2","castAlAlloys"),("alsheet","materialKeyLevel2","sheetAlAlloys"),("alext","materialKeyLevel2","extrudedAlAlloys"),("alforg","materialKeyLevel2","forgedAlAlloys"),("mg","materialKeyLevel2","MgAndMgAlloys"),("cu","materialKeyLevel2","pureCu"),("ndfeb","materialKeyLevel2","magnetAlloysNdFeB"),("pcb","materialKeyLevel1","PCBelectronics"),("pe","materialKeyLevel1","powerElectronics"),("cat","materialKeyLevel1","catalysts"),("batt","materialKeyLevel1","batteryMaterials"),("rest","materialKeyLevel0","undefinedMaterials")]
worst=0;n=0;bad=[]
for dt in D['drivetrains']:
  d=pd.read_csv(f'/mnt/user-data/uploads/FutuRaMVehiclesV2/ELV_1980_2050_{dt}.csv',usecols=['productKeyLevel2','productionYear','parameterCode','materialKeyLevel0','materialKeyLevel1','materialKeyLevel2','materialKeyLevel3','materialKeyLevel4','element','value'],low_memory=False,keep_default_na=False)
  d=d[d.productionYear<=2030]; d['seg']=d.productKeyLevel2.str[-4:].map(SEG)
  mc=d[d.parameterCode=='m-c']; em=d[d.parameterCode=='e-m']
  tot=mc.groupby(['seg','productionYear']).value.sum()
  for (s,y),v in tot.items():
    p=D['total'][dt][s]['kg'][Y.index(y)]; e=abs(p-v)/v; n+=1; worst=max(worst,e)
    if e>1e-3: bad.append((dt,s,y,'total',v,p))
  for k,col,val in MAP:
    g=mc[mc[col]==val].groupby(['seg','productionYear']).value.sum()
    for (s,y),v in g.items():
      p=D['mat'][dt][s].get(k,[0]*99)[Y.index(y)]; n+=1
      if abs(p-v)>max(1e-3*abs(v),1e-4): bad.append((dt,s,y,k,v,p))
  g=em.groupby(['seg','productionYear','element']).value.sum()
  for (s,y,el),v in g.items():
    p=D['el'][dt][s].get(el,[0]*99)[Y.index(y)]; n+=1
    if abs(p-v)>max(1e-3*abs(v),1e-6): bad.append((dt,s,y,el,v,p))
print('values compared:',n,'mismatches:',len(bad),'worst total rel err:',worst); print(bad[:10])
