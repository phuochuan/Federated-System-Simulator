"""Paired read-only decision replay and selected-only mechanism diagnostics."""
from collections import defaultdict
import copy
import hashlib
import itertools
import json
import math
from pathlib import Path
import sqlite3
import statistics as stats

from fuzzy_uncertainty_workflow import ROOT,api,atomic,digest,immutable
from fuzzy_uncertainty_reports import CSV,summary
from controlled_ablation_reports import ranking_comparison

POLICIES=('A1','A3','A4')
CHANNELS={'timing':(True,False),'reliability':(False,True),'both':(True,True)}


def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def read_cache(path):
    doc=json.loads(Path(path).read_text())
    if doc['payloadHash']!=digest(doc['payload']):raise RuntimeError('Mechanism cache hash mismatch: '+str(path))
    return doc['payload']


def cache(study,name,request,context):
    path=study.folder/'mechanism-cache'/name
    identity=digest(dict(request=request,context=context,protocolHash=digest(study.config),runtime=study.runtime))
    if path.exists():
        value=read_cache(path)
        if value['identity']!=identity:raise RuntimeError('Mechanism input/protocol identity mismatch')
        return value
    result=api(study.base,'/research/final-robustness/replay',request)
    if set(result)!=set(POLICIES):raise RuntimeError('Only the three frozen policies may be replayed')
    observations=result['A1']['observations']
    if any(v['observations']!=observations or v['engine']!='FuzzyTopsisEngine' for v in result.values()):raise RuntimeError('Replay criteria/engine mismatch')
    for row in result['A1']['matrix']['rows'].values():
        if any(cell['lower']!=cell['middle'] or cell['upper']!=cell['middle'] for cell in row):raise RuntimeError('Nonzero A1 TFN')
    value=dict(identity=identity,context=context,request=request,results=result)
    atomic(path,dict(payload=value,payloadHash=digest(value)))
    return value


def collect_historical(study):
    c=study.config;source=ROOT/c['historicalReplayInputs']
    # Published immutable observations, never published final test scores.
    if source.exists():
        registration=json.loads((study.folder/'preregistration.json').read_text())
        if registration['historicalInputSHA256']!=sha(source):raise RuntimeError('Historical input differs from preregistered bytes')
        immutable(study.folder/'historical-input-identity.json',dict(path=c['historicalReplayInputs'],sha256=sha(source)))
        with source.open(encoding='utf-8') as f:
            inputs=[json.loads(line) for line in itertools.islice(f,1000)]
    elif c.get('smoke'):
        inputs=[]
        with sqlite3.connect((study.folder/'experiments.db').as_uri()+'?mode=ro',uri=True) as db:
            for conf,m in db.execute('SELECT config,metrics FROM rounds r JOIN experiments e ON e.id=r.experiment_id ORDER BY r.rowid LIMIT 2'):
                m=json.loads(m);inputs.append(dict(config=json.loads(conf),selectorInput=m['selectorInput'],round=m['roundId']))
    else:raise RuntimeError('Immutable historical replay input is missing; restore the published input, do not invent observations')
    if not inputs:raise RuntimeError('Insufficient immutable decision evidence before research training')
    n=min(len(inputs),c['historicalReplayStates'])
    positions=[round(i*(len(inputs)-1)/max(1,n-1)) for i in range(n)]
    files=[]
    for pos in positions:
        saved=inputs[pos];state=digest({k:saved[k] for k in ('config','selectorInput','round')})
        name=Path(saved['config']['manifestPath']).name
        try:origin_alpha=float(name[1:].split('-p')[0]);origin_partition=int(name.split('-p')[1])
        except (ValueError,IndexError):origin_alpha=origin_partition=None
        for scenario in c['scenarios']:
            for channel,(timing,reliability) in CHANNELS.items():
                request=copy.deepcopy({k:saved[k] for k in ('config','selectorInput','round')})
                request['config']['fuzzySelection']=dict(c['widthSettings'],weights=c['weights'],observationNoise=dict(scenario=scenario,timing=timing,reliability=reliability))
                context=dict(cohort='historical',state=state,scenario=scenario,channel=channel,round=saved['round'],
                    alpha=origin_alpha,partition=origin_partition,seed=saved['config']['seed'],experiment='historical',
                    policy=saved['config']['fuzzySelection']['uncertaintyMode'],sourceScenario=(saved['config']['fuzzySelection'].get('observationNoise') or {}).get('scenario','U0'))
                name=f'historical/{state}-{scenario}-{channel}.json'
                cache(study,name,request,context);path=study.folder/'mechanism-cache'/name
                files.append(dict(path=path.relative_to(study.folder).as_posix(),sha256=sha(path)))
        print(f'[FINAL-OFFLINE] immutable state {len(files)//(len(c["scenarios"])*3)}/{n}; timing/reliability/both diagnostics only',flush=True)
    immutable(study.folder/'historical-replay-index.json',dict(states=n,files=files,scope='Decision-only; histories/outcomes unchanged; historical states are not independent new FL trials'))


def collect_run(study,run):
    eid=run['config']['experimentId'];rounds=study.config['mechanismRounds']
    with sqlite3.connect((study.folder/'experiments.db').as_uri()+'?mode=ro',uri=True) as db:
        for (text,) in db.execute('SELECT metrics FROM rounds WHERE experiment_id=? AND round_id IN ('+','.join('?' for _ in rounds)+') ORDER BY round_id',(eid,*rounds)):
            m=json.loads(text)
            request=dict(config=run['config'],selectorInput=m['selectorInput'],round=m['roundId'])
            context=dict(cohort='online',state=eid+':'+str(m['roundId']),experiment=eid,round=m['roundId'],
                alpha=run['alpha'],partition=run['partition'],seed=run['seed'],scenario=run['scenario'],channel='both',policy=run['policy'],sourceScenario=run['scenario'])
            value=cache(study,f"online/{eid}-r{m['roundId']:04d}.json",request,context)
            predicted=value['results'][run['policy']]['ranking'][:run['config']['selectedPerRound']]
            if predicted!=m['selectedIds']:raise RuntimeError('Saved-state replay does not reproduce the actual committed selection')


def margins(result,k):
    rank=result['ranking'];scores=result['scores'];k=min(k,len(rank))
    chosen=[scores[str(i)] for i in rank[:k]];rest=[scores[str(i)] for i in rank[k:]]
    return dict(boundaryMargin=chosen[-1]-rest[0] if chosen and rest else None,
        scoreSeparation=stats.mean(chosen)-stats.mean(rest) if chosen and rest else None)


def export_replay(study):
    folder=study.folder
    cols=['cohort','state','experiment','alpha','partition','seed','round','scenario','channel','sourcePolicy','sourceScenario']
    comparisons=CSV(folder,'mechanism-ranking.csv',cols+['kind','policy','control','spearman','kendall','topKOverlap','jaccard','changedSelected','meanAbsoluteScoreDifference','commonCandidates','feasiblePoolJaccard','boundaryMargin','scoreSeparation','selectorMs'])
    widths=CSV(folder,'mechanism-widths.csv',cols+['policy','client','criterion','width','lower','middle','upper','timeHistory','reliabilityHistory','selectionCount','coldStart','fallback','saturated','endpointClipped'])
    changes=defaultdict(lambda:[0,0]);dist=defaultdict(list);rates=defaultdict(lambda:[0,0,0,0]);online={};files=[]
    try:
        for path in sorted((folder/'mechanism-cache').rglob('*.json')):
            v=read_cache(path);context=dict(v['context']);context['sourcePolicy']=context.pop('policy','historical');req=v['request'];result=v['results'];k=req['config']['selectedPerRound']
            expected=digest(dict(request=req,context=v['context'],protocolHash=digest(study.config),runtime=study.runtime))
            if v['identity']!=expected:raise RuntimeError('Mechanism cache belongs to a different protocol/runtime')
            files.append(dict(path=path.relative_to(folder).as_posix(),sha256=sha(path)))
            profiles={str(p['clientId']):p for p in req['selectorInput']['eligibleClients']}
            for policy,r in result.items():
                for client,columns in r['widths'].items():
                    p=profiles[client]
                    for criterion,u in columns.items():
                        j=next(i for i,x in enumerate(r['matrix']['criteria']) if x['name']==criterion);cell=r['matrix']['rows'][client][j];x=cell['middle']
                        clipped=x*(1-u)<1e-9 if criterion=='estimatedTime' else x-u<0 or x+u>1
                        history=len(p.get('timeResiduals' if criterion=='estimatedTime' else 'reliabilityResiduals',[]))
                        fallback=policy=='A4' and (criterion=='learningUtility' or history<5)
                        widths.row(**context,policy=policy,client=client,criterion=criterion,width=u,**cell,
                            timeHistory=len(p.get('timeResiduals',[])),reliabilityHistory=len(p.get('reliabilityResiduals',[])),selectionCount=p['selectionCount'],coldStart=p['selectionCount']==0,fallback=fallback,saturated=u>=.45,endpointClipped=clipped)
                        group=(context['cohort'],context['scenario'],context['channel'],policy,criterion)
                        dist[group].append(u);rate=rates[group]
                        rate[0]+=int(p['selectionCount']==0);rate[1]+=int(fallback);rate[2]+=int(u>=.45);rate[3]+=int(clipped)
            for policy in ('A3','A4'):
                r=result[policy];a=result['A1'];metrics=ranking_comparison(a,r,k)
                pool=set(a['ranking'])|set(r['ranking']);overlap=set(a['ranking'])&set(r['ranking'])
                comparisons.row(**context,kind='width',policy=policy,control='A1',**metrics,
                    feasiblePoolJaccard=len(overlap)/len(pool) if pool else None,**margins(r,k),selectorMs=r['selectorMs'])
                key=(context['cohort'],context['scenario'],context['channel'],policy);changes[key][0]+=1;changes[key][1]+=int(metrics['changedSelected']>0)
                if context['cohort']=='online':online[(context['experiment'],context['round'],policy)]=dict(**metrics,**margins(r,k))
            # Same state/channel U0 reference; candidate-pool changes are explicit.
            if context['cohort']=='historical' and context['scenario']!='U0':
                base=folder/'mechanism-cache/historical'/f"{context['state']}-U0-{context['channel']}.json"
                if not base.exists():raise RuntimeError('Missing paired U0 replay cache')
                baseline=read_cache(base)['results']
                for policy,r in result.items():
                    a=baseline[policy];pool=set(a['ranking'])|set(r['ranking']);common=set(a['ranking'])&set(r['ranking'])
                    comparisons.row(**context,kind='noise',policy=policy,control=policy+'@U0',**ranking_comparison(a,r,k),
                        feasiblePoolJaccard=len(common)/len(pool) if pool else None,**margins(r,k),selectorMs=r['selectorMs'])
    finally:comparisons.close();widths.close()
    result=dict(selectionChangeFractions=[dict(cohort=k[0],scenario=k[1],channel=k[2],policy=k[3],states=v[0],changed=v[1],fraction=v[1]/v[0]) for k,v in sorted(changes.items())],
        widths=[dict(cohort=k[0],scenario=k[1],channel=k[2],policy=k[3],criterion=k[4],**summary(v),
            coldStartFrequency=rates[k][0]/len(v),fallbackFrequency=rates[k][1]/len(v),saturationFrequency=rates[k][2]/len(v),endpointClippingFrequency=rates[k][3]/len(v)) for k,v in sorted(dist.items())],
        scope='Historical channel sensitivity and bounded online saved-state replay; no unselected-client counterfactual learning outcomes')
    atomic(folder/'mechanism-replay-summary.json',result)
    return online,files


def class_diagnostics(manifest,selected):
    counts=[0]*7
    for client in manifest['clients']:
        if client['clientId'] in selected:
            for j,n in enumerate(client['labelHistogram']):counts[j]+=n
    total=sum(counts);prob=[x/total for x in counts if x] if total else []
    return dict(selectedClassCoverage=sum(x>0 for x in counts)/7,selectedClassEntropy=-sum(p*math.log(p) for p in prob)/math.log(7) if prob else None,selectedClassCounts=counts)
