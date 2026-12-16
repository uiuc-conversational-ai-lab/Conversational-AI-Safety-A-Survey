"""Offline verification and reproducible summaries of the public release."""
import argparse
import json
import hashlib
import subprocess
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from repro import ROOT
from repro import scope

L = ['utterance','dialogue','multi_session','agency','cross_level']
MERGE = {'interaction':'dialogue','trajectory':'dialogue','relationship':'multi_session'}
P = ROOT/'paper_counts'
DATA = ROOT/'data'
BUILD = ROOT/'build'

def read(name): return pd.read_csv(P/f'{name}.csv')

def canonical(df):
    return df.assign(level4=df.final_level.replace(MERGE))
def included(df):
    return canonical(df[df.label.eq('CORE')&df.in_scope_A.eq('yes')&df.in_scope_B.eq('yes')])
def tab(df,rows,cols,template):
    if isinstance(rows,list):
        x=df.groupby(rows+[cols]).size().unstack(fill_value=0)
    else:
        x=pd.crosstab(df[rows],df[cols])
    return x.reindex(index=template.index,columns=template.columns,fill_value=0).astype(int)
def difference(a,b,name):
    out=a-b
    if (out<0).any().any():raise ValueError(f'{name}: final count below historical count')
    assert int(out.to_numpy().sum())==24
    return out

def verify():
    pf=pd.read_csv(DATA/'prefilter_original.csv.gz')
    sc=pd.read_csv(DATA/'screening_original.csv.gz')
    c=pd.read_csv(DATA/'coded_original.csv.gz')
    assert pf.paper_id.is_unique and sc.paper_id.is_unique and c.paper_id.is_unique
    assert len(pf)==108422 and pf.kw_match.sum()==44904
    assert not set(sc.paper_id)-set(pf.paper_id)
    matches=sc[sc.kw_match]
    assert len(matches)==44904 and matches.screened.sum()==44704
    assert len(matches[~matches.screened])==200
    assert set(c.paper_id)==set(matches[matches.label.isin(['CORE','PARTIAL'])].paper_id)
    assert len(c)==8674
    assert c.scope_group.eq('in').equals(c.in_scope_A.eq('yes') & c.in_scope_B.eq('yes'))
    inc=included(c)
    assert len(inc)==5715
    flow=read('flow').set_index('stage')
    actual={'keyword_matches_screened':int(matches.screened.sum()),'screened_out':int(matches.label.eq('OUT').sum()),'coded':len(c),'included':len(inc),'excluded_partial':int(c.label.eq('PARTIAL').sum()),'excluded_core_uncertain':int((c.label.eq('CORE')&c.scope_group.eq('uncertain')).sum()),'excluded_core_out':int((c.label.eq('CORE')&c.scope_group.eq('out')).sum())}
    assert actual==flow.original.to_dict()
    assert (flow.original+flow.additional==flow.final).all()
    g=read('growth').set_index(['family','year'])
    f=read('level_trends').set_index(['family','year']).reindex(g.index,fill_value=0)[L]
    t=read('contribution_by_level').set_index('final_type')[L]
    s=read('evaluation_scope').set_index('level').reindex(L)
    ct=read('contribution').set_index('final_type').papers
    assert g.denominator.sum()==108422 and g.n.sum()==5739
    assert (g.n==f.sum(axis=1)).all()
    np.testing.assert_allclose(g.percent,100*g.n/g.denominator,rtol=1e-8)
    assert t.sum(axis=1).equals(ct.reindex(t.index))
    assert t.sum(axis=0).equals(f.sum(axis=0)) and s.sum(axis=1).tolist()==f.sum(axis=0).tolist()
    assert f.sum(axis=0).tolist()==[4149,790,90,665,45]
    assert t.loc['defense','utterance']==2219 and ct['defense']==2769
    diffs={'level_by_year':difference(f,tab(inc,['family','year'],'level4',f),'level_by_year'),
           'contribution_by_level':difference(t,tab(inc,'final_type','level4',t),'contribution_by_level'),
           'evaluation_scope':difference(s,tab(inc,'level4','final_span',s),'evaluation_scope')}
    BUILD.mkdir(exist_ok=True)
    for name,frame in diffs.items():frame.to_csv(BUILD/f'additional_{name}_aggregate.csv')
    # Optional actual additional outputs. Never infer identities from marginal totals.
    a,b=DATA/'screening_additional.csv',DATA/'coded_additional.csv'
    if a.exists()!=b.exists(): raise ValueError('Both additional CSV files must be supplied together.')
    if a.exists():
        sa,ca=pd.read_csv(a),pd.read_csv(b)
        assert len(sa)==200 and sa.paper_id.is_unique and set(sa.paper_id)==set(matches[~matches.screened].paper_id)
        assert sa.label.value_counts().to_dict()=={'OUT':165,'CORE':30,'PARTIAL':5}
        assert len(ca)==35 and ca.paper_id.is_unique and set(ca.paper_id)==set(sa[sa.label.isin(['CORE','PARTIAL'])].paper_id)
        joined=ca.merge(sa[['paper_id','label']],on='paper_id',suffixes=('','_screen'),validate='one_to_one')
        assert joined.label.eq(joined.label_screen).all()
        assert ca.scope_group.eq('in').equals(ca.in_scope_A.eq('yes')&ca.in_scope_B.eq('yes'))
        assert len(included(ca))==24
        full=included(pd.concat([c,ca],ignore_index=True))
        assert len(full)==5739 and full.paper_id.is_unique
        assert tab(full,['family','year'],'level4',f).equals(f)
        assert tab(full,'final_type','level4',t).equals(t)
        assert tab(full,'level4','final_span',s).equals(s)
        print('Final paper-level outputs verified: 5,739 included papers.')
    else:
        print('Original paper-level outputs verified: 8,674 coded, 5,715 included.')
        print('Final aggregates verified: 8,709 coded, 5,739 included. Follow-up paper-level outputs absent: 24 included papers; aggregate differences written to build/.')
    for config in (ROOT/'run_configs').glob('*.json'):
        cfg=json.loads(config.read_text())
        if 'prompt' in cfg and 'prompt_sha256' in cfg:
            prompt = 'adjudicate_ml_v1_system.txt' if cfg['prompt']=='adjudicate_ml_v1.txt' else cfg['prompt']
            assert hashlib.sha256((ROOT/'prompts'/prompt).read_bytes()).hexdigest()==cfg['prompt_sha256'],config.name
    subprocess.run([sys.executable,str(ROOT/'scripts/score_annotations.py')],check=True)
    print('Verification passed.')
    return 0

def plot():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    g=read('growth'); f=read('level_trends')
    names=['Utterance','Dialogue','Multi-session','Agency','Cross-level'];colors=['#355C7D','#419D91','#8964A5','#D18A3D','#9da3a6']
    fig,axes=plt.subplots(2,2,figsize=(13,9),layout='constrained')
    a,b,c,d=axes.flat
    for fam, group in g.groupby('family'):
        a.plot(group.year,group.percent,marker='o',label=fam)
    a.legend();a.set(ylabel='Share of publications (%)',title='a  Growth of safety research')
    f=f[f.year>=2024].sort_values(['family','year'],ascending=[False,True]); bottom=np.zeros(len(f))
    for level,name,color in zip(L,names,colors):
        y=100*f[level].to_numpy()/f[L].sum(axis=1).to_numpy()
        b.bar(np.arange(len(f)),y,bottom=bottom,label=name,color=color);bottom+=y
    b.set_xticks(np.arange(len(f)),[f'{r.family}\n{r.year}' for r in f.itertuples()])
    b.set(ylabel='Share of included papers (%)',title='b  Changing research focus');b.legend(fontsize=8)
    co=read('contribution');labels=co.final_type.str.replace('_',' ')
    c.barh(labels,co.papers,color='#355C7D');c.invert_yaxis();c.bar_label(c.containers[0]);c.set(title='c  Main contribution',xlabel='Papers')
    t=read('contribution_by_level'); vals=t[L].to_numpy(); pct=100*vals/vals.sum(axis=1,keepdims=True)
    im=d.imshow(pct,cmap='Blues',vmin=0,vmax=100,aspect='auto')
    d.set_xticks(range(len(L)),names,rotation=35,ha='right');d.set_yticks(range(len(t)),t.final_type.str.replace('_',' '))
    for i in range(len(t)):
        for j in range(len(L)): d.text(j,i,f'{pct[i,j]:.1f}%\n({vals[i,j]})',ha='center',va='center',fontsize=8,color='white' if pct[i,j]>55 else 'black')
    d.set(title='d  Research level by contribution')
    BUILD.mkdir(exist_ok=True)
    for ext in ['pdf','png']:fig.savefig(BUILD/f'research_trends_reproduced.{ext}',dpi=200)
    plt.close(fig)
    print('Created data-equivalent plots in build/ (not a pixel-identical recreation of the supplied artwork).')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='cmd',required=True)
    for x in ['verify','run','status','scope','provenance']:sub.add_parser(x)
    e=sub.add_parser('extend');e.add_argument('--venue',required=True);e.add_argument('--year',required=True,type=int)
    a=p.parse_args()
    if a.cmd=='verify':verify()
    elif a.cmd=='run':verify();plot()
    elif a.cmd=='status':
        print('Published aggregate snapshot: 5,739 included. Original paper-level snapshot: 5,715 included. Run verify for precise coverage.')
    elif a.cmd=='scope':
        print((ROOT/'config/scope.toml').read_text())
    elif a.cmd=='provenance':
        for file in sorted([*P.glob('*.csv'),*DATA.glob('*.csv*'),*(ROOT/'annotation').glob('*.csv'),*(ROOT/'prompts').glob('*.txt')]):
            print(hashlib.sha256(file.read_bytes()).hexdigest(),file.relative_to(ROOT))
    elif a.cmd=='extend':
        venue=scope.load().venue(a.venue)
        print(f'Plan for {venue.name} {a.year}: create a new snapshot, collect records, apply frozen keywords, screen, code twice and adjudicate. See docs/EXTENDING.md. No files changed and no requests sent.')
if __name__=='__main__':main()
