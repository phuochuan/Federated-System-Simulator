import copy
import json
from pathlib import Path
from types import SimpleNamespace
import sys
import pytest

sys.path.insert(0,str(Path(__file__).parent))
import final_robustness_workflow as workflow
from final_robustness_analysis import contrasts,partition_inference,time_decomposition,maximum_drawdown,generate
from final_robustness_mechanisms import cache,read_cache,class_diagnostics


def config():return json.loads((workflow.ROOT/'configurations/fuzzy-robustness-final.json').read_text())


def test_frozen_matrix_has_no_extra_policies_or_training_channel_ablations():
    c=config();workflow.validate_protocol(c);d=workflow.design(c)
    assert len(d)==324 and len(d)*c['rounds']==22680
    assert {r['policy'] for r in d}=={'A1','A3','A4'}
    for key,value in [('policies',['A1','A2','A3']),('scenarios',['U0','U2']),('rounds',10)]:
        altered=copy.deepcopy(c);altered[key]=value
        with pytest.raises(ValueError):workflow.validate_protocol(altered)
    c['smoke']=True
    with pytest.raises(ValueError):workflow.validate_protocol(c)


def synthetic_effects():
    c=config();runs=[]
    for p in c['partitionSeeds']:
        j=p-7000
        for a in c['alphas']:
            for u in c['scenarios']:
                for s in c['trainingSeeds']:
                    baseline=.6+s*.00001
                    # Strong-heterogeneity U2 remains unfavorable despite reduced degradation.
                    gain=(-.03 if u=='U0' else -.01 if u=='U2' else -.02) + j*.0001 if a==.1 else (-.01 if u=='U0' else -.005 if u=='U2' else -.007)
                    for policy in c['policies']:
                        runs.append(dict(policy=policy,alpha=a,scenario=u,partition=p,seed=s,accuracy=baseline+(gain if policy!='A1' else 0)))
    return c,runs


def test_h1_h2_h3_pair_within_seed_then_partition_and_preserve_dependence():
    c,runs=synthetic_effects();result=contrasts(runs,c)
    h=result['primary']
    assert h['H1']['mean']==pytest.approx(-.00965)
    assert h['H2']['mean']==pytest.approx(.02)
    assert h['H3']['mean']==pytest.approx(.015)
    assert all(v['independentPartitions']==6 and v['descriptiveSeedPairs']==12 for v in h.values())
    assert all(v['familySize']==3 for v in h.values())
    assert len(h['H1']['leaveOnePartitionOut'])==6
    assert h['H1']['classification']=='UNFAVORABLE_PARTITION_INTERVAL'
    assert h['H2']['mean']>0 and h['H1']['mean']<0  # Robustness does not imply U2 superiority.
    assert result['relativeDegradation']['A3/accuracy/a0.5']['mean']==pytest.approx(.005)
    partial=[r for r in runs if not (r['partition']==7006 and r['seed']==43)]
    assert contrasts(partial,c)['primary']['H1']['interval'] is None


def test_family_interval_wider_than_exploratory_and_lopo_cannot_add_units():
    vals={i:float(i)/100 for i in range(6)}
    a=partition_inference(vals,6,1);b=partition_inference(vals,6,3)
    assert b['interval'][0]<a['interval'][0] and b['interval'][1]>a['interval'][1]
    assert all(v['n']==5 for v in b['leaveOnePartitionOut'])
    assert partition_inference({0:0.,1:0.},6)['classification']=='INSUFFICIENT_PARTITIONS'
    assert partition_inference({i:.01 for i in range(6)},6,3)['classification']=='INCONCLUSIVE'


def test_error_decomposition_and_training_only_class_mix():
    d=time_decomposition(2.2,2.,2.4,2.64)
    assert d['totalSignedPredictionError']==pytest.approx(d['historicalPredictionError']+d['simulatedJitterEffect']-d['injectedObservationError'])
    m={'clients':[{'clientId':1,'labelHistogram':[2,2,0,0,0,0,0]},{'clientId':2,'labelHistogram':[0,0,5,0,0,0,0]}]}
    result=class_diagnostics(m,{1})
    assert result['selectedClassCoverage']==pytest.approx(2/7)
    assert result['selectedClassCounts']==[2,2,0,0,0,0,0]
    assert maximum_drawdown([.5,.6,.7])==0
    assert maximum_drawdown([.5,.7,.6,.8,.4])==pytest.approx(.4)
    assert maximum_drawdown([]) is None


def test_cache_has_no_outcome_request_and_detects_corruption(tmp_path,monkeypatch):
    import final_robustness_mechanisms as module
    sent=[]
    def replay(base,route,payload):
        sent.append(payload)
        return {p:dict(engine='FuzzyTopsisEngine',observations={},matrix={'rows':{}},ranking=[],scores={}) for p in ('A1','A3','A4')}
    monkeypatch.setattr(module,'api',replay)
    study=SimpleNamespace(folder=tmp_path,base='unused',config={},runtime={})
    request=dict(config={},selectorInput={'history':{},'eligibleClients':[]},round=1)
    cache(study,'online/one.json',request,{'cohort':'online'});cache(study,'online/one.json',request,{'cohort':'online'})
    assert len(sent)==1 and set(sent[0])=={'config','selectorInput','round'}
    path=tmp_path/'mechanism-cache/online/one.json';v=json.loads(path.read_text());v['payloadHash']='bad';path.write_text(json.dumps(v))
    with pytest.raises(RuntimeError,match='hash mismatch'):read_cache(path)


def test_empty_failed_stage_still_writes_explicit_reports_and_figures(tmp_path):
    study=SimpleNamespace(folder=tmp_path,state={'runs':{},'progress':{'workflowStatus':'BLOCKED'}},config=config())
    result=generate(study)
    assert result['status']=='INCOMPLETE' and not result['integrity']['passed']
    assert result['integrity']['expectedResearchRuns']==324
    assert len(list((tmp_path/'figures').glob('*.png')))==13
    assert 'H2 denotes reduced relative degradation' in (tmp_path/'final-robustness-report.md').read_text()
