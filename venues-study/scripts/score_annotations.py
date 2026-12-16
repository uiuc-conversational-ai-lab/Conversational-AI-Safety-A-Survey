"""Recompute independent human agreement and model-majority agreement from the released votes."""
from collections import Counter
from pathlib import Path
import argparse
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RATERS = ['rater_1','rater_2','rater_3']

def fleiss(counts):
    n = counts.sum(axis=1)
    observed = ((counts * (counts - 1)).sum(axis=1) / (n * (n - 1))).mean()
    expected = ((counts.sum(axis=0) / n.sum()) ** 2).sum()
    return (observed - expected) / (1 - expected)

def cohen(model, human):
    m,h = list(model),list(human)
    n = len(m)
    a,b = Counter(m),Counter(h)
    observed = sum(x == y for x,y in zip(m,h)) / n
    expected = sum(a[x]*b[x] for x in set(a)|set(b))/n**2
    return (observed - expected)/(1-expected)

def score():
    votes = pd.read_csv(ROOT/'annotation/annotation_votes.csv')
    key = pd.read_csv(ROOT/'annotation/main_key.csv').set_index('validation_id')
    original = votes[votes.field.eq('level')].set_index('validation_id').sort_index()
    merged = votes[votes.field.eq('level4')].set_index('validation_id').sort_index()
    mapping = {'interaction':'dialogue','trajectory':'dialogue'}
    pd.testing.assert_frame_equal(original[RATERS].replace(mapping), merged[RATERS])
    assert len(key)==100 and key.index.is_unique and len(votes)==400
    results, matrices = [], {}
    for field,d in votes.groupby('field',sort=False):
        d=d.set_index('validation_id').sort_index()
        assert d.index.is_unique and set(d.index)==set(key.index)
        h=d[RATERS]
        complete=h.dropna()
        labels=sorted(set(complete.stack()))
        counts=np.array([[Counter(row)[l] for l in labels] for row in complete.to_numpy()])
        k=fleiss(counts)
        rng=np.random.default_rng(20261208)
        ci=np.quantile([fleiss(counts[rng.integers(len(counts),size=len(counts))]) for _ in range(2000)],[.025,.975])
        majority=h.apply(lambda r: next((x for x,n in Counter(r.dropna()).items() if n>=2),None),axis=1)
        ok=majority.notna()
        model=key.loc[d.index,'final_'+('level' if field=='level4' else field)]
        if field=='level4': model=model.replace(mapping)
        correct=model[ok]==majority[ok]
        w=key.loc[d.index,'weight']
        results.append(dict(unanimous=int((counts.max(axis=1)==3).sum()),mean_pairwise_agreement=np.mean([(h.loc[h[x].notna() & h[y].notna(), x]==h.loc[h[x].notna() & h[y].notna(), y]).mean() for i,x in enumerate(RATERS) for y in RATERS[i+1:]]),weighted_majority_coverage=w[ok].sum()/w.sum(),weighted_lower_bound=w[ok][correct].sum()/w.sum(),weighted_upper_bound=(w[ok][correct].sum()+w[~ok].sum())/w.sum(),field=field,papers=len(d),complete=len(complete),missing=len(d)-len(complete),fleiss_kappa=k,ci_low=ci[0],ci_high=ci[1],majority=int(ok.sum()),unclear_majority=int(majority.eq('unclear').sum()),no_majority=int((~ok).sum()),model_agree=int(correct.sum()),model_kappa=cohen(model[ok],majority[ok]),raw_agreement_resolved=correct.mean(),weighted_agreement_resolved=np.average(correct,weights=w[ok])))
        matrices[field]=pd.crosstab(model.rename('model_label'),majority.fillna('no majority').rename('human_majority'))
    return pd.DataFrame(results),matrices

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--out',type=Path,default=ROOT/'build'/'annotation');args=ap.parse_args()
    scores, matrices=score()
    expected=pd.read_csv(ROOT/'annotation/annotation_agreement_corrected.csv')
    assert set(scores.columns)==set(expected.columns)
    scores=scores[expected.columns]
    for c in scores.columns:
        if c=='field': assert scores[c].tolist()==expected[c].tolist()
        else: np.testing.assert_allclose(scores[c],expected[c],rtol=0,atol=1e-10,err_msg=c)
    for field,matrix in matrices.items():
        expected_matrix=pd.read_csv(ROOT/f'annotation/annotation_confusion_{field}.csv',index_col=0)
        pd.testing.assert_frame_equal(matrix.reindex(index=expected_matrix.index,columns=expected_matrix.columns,fill_value=0),expected_matrix,check_names=False)
    args.out.mkdir(parents=True,exist_ok=True)
    scores.to_csv(args.out/'agreement.csv',index=False)
    for f,m in matrices.items(): m.to_csv(args.out/f'confusion_{f}.csv')
    print(scores[['field','complete','fleiss_kappa','model_agree','majority','model_kappa','weighted_agreement_resolved']].to_string(index=False))
    print('All released agreement statistics and four confusion matrices reproduced.')
if __name__=='__main__':main()
