"""Scenario-aware contrasts, partition inference and selected-only mechanism joins."""
from collections import defaultdict
import json
import math
from pathlib import Path
import sqlite3
import statistics as stats

from scipy.stats import t,spearmanr
from fuzzy_uncertainty_workflow import ROOT,atomic,digest,immutable
from fuzzy_uncertainty_reports import CSV,summary
from final_robustness_mechanisms import export_replay,class_diagnostics,read_cache,sha

METRICS=('accuracy','macroF1','loss','minorityRecall','tailAccuracySD','maximumAccuracyDrawdown',
    'completionRate','selectionGini','opportunityGini','feasibleSelectionCoverage','maxStaleness','virtualSeconds','simulatedOnlySeconds','physicalSeconds','physicalWorkerSeconds','selectorMs')


def partition_inference(values,expected=6,family=1,alpha=.05,raw_pairs=None):
    """Each supplied value is already a paired within-partition contrast."""
    ids=sorted(values);v=[values[p] for p in ids];n=len(v)
    mean=stats.mean(v) if v else None;sd=stats.stdev(v) if n>1 else None
    complete=n==expected;interval=None
    if complete and n>=3:
        radius=float(t.ppf(1-alpha/(2*family),n-1))*sd/math.sqrt(n)
        interval=[mean-radius,mean+radius]
    label='INSUFFICIENT_PARTITIONS' if not complete else 'INCONCLUSIVE'
    if interval and sd and sd>1e-12 and interval[0]>0:label='POSITIVE_PARTITION_INTERVAL'
    elif interval and sd and sd>1e-12 and interval[1]<0:label='UNFAVORABLE_PARTITION_INTERVAL'
    raw=list(raw_pairs or [])
    lopo=[dict(omitted=p,n=n-1,mean=stats.mean(values[q] for q in ids if q!=p)) for p in ids] if n>1 else []
    return dict(independentPartitions=n,expectedPartitions=expected,mean=mean,median=stats.median(v) if v else None,
        partitionEffectSD=sd,partitionEffects=[dict(partition=p,effect=values[p]) for p in ids],
        partitionPositive=sum(x>1e-12 for x in v),partitionNegative=sum(x< -1e-12 for x in v),partitionTied=sum(abs(x)<=1e-12 for x in v),
        meanPairedEffect=stats.mean(raw) if raw else mean,medianPairedEffect=stats.median(raw) if raw else None,
        pairedEffectSD=stats.stdev(raw) if len(raw)>1 else None,descriptiveSeedPairs=len(raw),
        positivePairs=sum(x>1e-12 for x in raw),negativePairs=sum(x< -1e-12 for x in raw),tiedPairs=sum(abs(x)<=1e-12 for x in raw),
        interval=interval,intervalCoverage=1-alpha/family,familySize=family,classification=label,
        standardizedPartitionEffect=mean/sd if sd else None,
        leaveOnePartitionOut=lopo,lopoMeanRange=[min(x['mean'] for x in lopo),max(x['mean'] for x in lopo)] if lopo else None,
        limitation='Partition-t approximation conditional on fixed common model/exogenous seeds. Six assignments give limited precision. Zero empirical SD does not establish certainty. No practical equivalence claim.')


def contrasts(runs,c):
    index={};duplicates=[]
    for r in runs:
        key=(r['policy'],r['alpha'],r['scenario'],r['partition'],r['seed'])
        if key in index:duplicates.append(key)
        index[key]=r
    results={};pairs=[];primary={};secondary={};degradation={};expected=len(c['partitionSeeds'])
    def g(policy,alpha,scenario,partition,seed,metric):
        a=index.get((policy,alpha,scenario,partition,seed));b=index.get(('A1',alpha,scenario,partition,seed))
        return None if not a or not b or a.get(metric) is None or b.get(metric) is None else a[metric]-b[metric]
    for policy in ('A3','A4'):
        for metric in METRICS:
            for alpha in c['alphas']:
                for scenario in c['scenarios']:
                    part={};raw=[]
                    for p in c['partitionSeeds']:
                        seed_values=[]
                        for seed in c['trainingSeeds']:
                            value=g(policy,alpha,scenario,p,seed,metric)
                            if value is not None:
                                seed_values.append(value);raw.append(value)
                                pairs.append(dict(policy=policy,metric=metric,alpha=alpha,scenario=scenario,partition=p,seed=seed,effect=value))
                        if len(seed_values)==len(c['trainingSeeds']):part[p]=stats.mean(seed_values)
                    results[f'{policy}/{metric}/a{alpha}/{scenario}']=partition_inference(part,expected,raw_pairs=raw)
                did={};raw_did=[]
                for p in c['partitionSeeds']:
                    values=[]
                    for seed in c['trainingSeeds']:
                        noisy=g(policy,alpha,'U2',p,seed,metric);base=g(policy,alpha,'U0',p,seed,metric)
                        if noisy is not None and base is not None:values.append(noisy-base);raw_did.append(noisy-base)
                    if len(values)==len(c['trainingSeeds']):did[p]=stats.mean(values)
                degradation[f'{policy}/{metric}/a{alpha}']=partition_inference(did,expected,raw_pairs=raw_did)
            # Each complete seed contributes a paired contrast before seed averaging.
            for hypothesis in ('H1','H2','H3'):
                part={};raw=[]
                for p in c['partitionSeeds']:
                    seed_values=[]
                    for seed in c['trainingSeeds']:
                        h1=g(policy,.1,'U2',p,seed,metric)
                        u0=g(policy,.1,'U0',p,seed,metric)
                        h1low=g(policy,1.,'U2',p,seed,metric);u0low=g(policy,1.,'U0',p,seed,metric)
                        value=h1 if hypothesis=='H1' else h1-u0 if hypothesis=='H2' and h1 is not None and u0 is not None else None
                        if hypothesis=='H3' and all(x is not None for x in (h1,u0,h1low,u0low)):value=(h1-u0)-(h1low-u0low)
                        if value is not None:seed_values.append(value);raw.append(value)
                    if len(seed_values)==len(c['trainingSeeds']):part[p]=stats.mean(seed_values)
                is_primary=policy=='A3' and metric=='accuracy'
                value=partition_inference(part,expected,family=3 if is_primary else 1,raw_pairs=raw)
                value.update(hypothesis=hypothesis,policy=policy,metric=metric,role='primary' if is_primary else 'secondary-exploratory')
                if hypothesis=='H1' and metric=='accuracy':value.update(practicalThreshold=.005,meanMeetsPracticalThreshold=value['mean'] is not None and value['mean']>=.005,intervalExceedsPracticalThreshold=value['interval'] is not None and value['interval'][0]>.005)
                (primary if is_primary else secondary)[hypothesis if is_primary else f'{policy}/{metric}/{hypothesis}']=value
    return dict(primary=primary,secondary=secondary,conditionalEffects=results,relativeDegradation=degradation,seedPairs=pairs,duplicateConditions=duplicates,
        interpretation='H2 is reduced degradation relative to U0, not necessarily positive G under U2. H3 is H2(alpha .1)-H2(alpha1). Only the three A3 Accuracy hypotheses share the Bonferroni primary family; secondary intervals are exploratory.')


def time_decomposition(predicted,base,nominal,effective):
    return dict(injectedObservationError=predicted-base,historicalPredictionError=nominal-base,
        simulatedJitterEffect=effective-nominal,totalSignedPredictionError=effective-predicted)


def maximum_drawdown(values):
    if not values:return None
    peak=values[0];worst=0.
    for value in values:
        peak=max(peak,value);worst=max(worst,peak-value)
    return worst


def generate(study):
    c=study.config;folder=study.folder;online,files=export_replay(study)
    trajectory=CSV(folder,'learning-trajectories.csv',['experiment','policy','alpha','scenario','partition','seed','round','accuracy','macroF1','loss','selectionGini','opportunityGini','virtualSeconds','physicalSeconds','selectorMs'])
    calibration=CSV(folder,'observation-calibration.csv',['experiment','policy','alpha','scenario','partition','seed','round','client','baseTime','observedTime','nominalTime','effectiveTime','physicalWorkerSeconds','injectedObservationError','historicalPredictionError','simulatedJitterEffect','totalSignedPredictionError','timeRelativeError','baseAcceptance','observedAcceptance','injectedAcceptanceError','nominalTimeRelativeDraw','nominalReliabilityRelativeDraw','probabilityClipped','accepted','brier','dropoutTriggered','deadlineFailure','timeWidth','reliabilityWidth','timeHistory','reliabilityHistory','timeFallback','reliabilityFallback','timeSaturated','reliabilitySaturated','timeSupportCovered','reliabilitySupportCovered'])
    decision=CSV(folder,'decision-quality.csv',['experiment','policy','alpha','scenario','partition','seed','round','available','feasible','missingOutcomeObservations','selected','accepted','completionRate','deadlineMisses','dropoutTriggered','meanObservedUtility','meanObservedTrainingLoss','changeFromLastObservedLoss','selectedClassCoverage','selectedClassEntropy','selectedClassCounts','proxyAccuracyGain','changedSelectedVsA1','boundaryMargin','scoreSeparation'])
    recalls=CSV(folder,'per-class-recall.csv',['experiment','policy','alpha','scenario','partition','seed','classId','recall','trainingSupport','minority'])
    failures=[];runs=[];calbins=defaultdict(lambda:[0,0.,0.]);moments=defaultdict(lambda:defaultdict(float));manifests={};noise={};pair_identity={};missing_cache=[]
    dbpath=folder/'experiments.db'
    try:
        if dbpath.exists():
            with sqlite3.connect(dbpath.as_uri()+'?mode=ro',uri=True) as db:
                for run in study.state['runs'].values():
                    cfg=run['config'];eid=cfg['experimentId'];audit=run['stage'].startswith('AUDIT')
                    row=db.execute('SELECT status,snapshot,error FROM experiments WHERE id=?',(eid,)).fetchone()
                    if not row:continue
                    status,snapshot,error=row;snapshot=json.loads(snapshot) if snapshot else {}
                    if audit:continue
                    meta={k:run[k] for k in ('policy','alpha','scenario','partition','seed')}
                    if run['policy'] not in c['policies'] or cfg['selection']!='fuzzy_topsis':failures.append(eid+': policy mismatch')
                    path=ROOT/cfg['manifestPath']/'manifest.json'
                    if str(path) not in manifests:manifests[str(path)]=json.loads(path.read_text())
                    manifest=manifests[str(path)]
                    obs_path=ROOT/run['observationTracePath']
                    if sha(obs_path)!=run['observationTraceHash']:raise RuntimeError('Observation trace changed')
                    if str(obs_path) not in noise:noise[str(obs_path)]=json.loads(obs_path.read_text())
                    obs_events=noise[str(obs_path)]['events']
                    trace_hash=sha(ROOT/cfg['scenarioTracePath'])
                    acc=[];physical=selector=accepted=selected=deadlines=dropouts=simulated_only=physical_worker=server_overhead=0;losses=[];utilities=[];entropies=[];coverage=[];changed=[];final=None;count=0;previous=None
                    for (text,) in db.execute('SELECT metrics FROM rounds WHERE experiment_id=? ORDER BY round_id',(eid,)):
                        m=json.loads(text);count+=1
                        if m['roundId']!=count or m['scenarioTraceHash']!=trace_hash:failures.append(eid+': round/trace mismatch')
                        expected_split='test' if count==cfg['rounds'] else 'proxy'
                        if m['evaluationSplit']!=expected_split or m['trajectoryEvaluationSplit']!='proxy':failures.append(eid+': evaluation leakage/split violation')
                        if m['currentFairnessLambda']!=0 or m['fairnessCredits']:failures.append(eid+': fairness scheduler enabled')
                        ev=m['trajectoryEvaluation'];fair=m['fairness'];acc.append(ev['accuracy']);physical+=m['wallClockSeconds'];selector+=m['selectorComputationMs']
                        simulated_only+=m['simulatedTrainingRoundSeconds'];server_overhead+=m['serverAggregationOverheadMs']/1000
                        trajectory.row(experiment=eid,**meta,round=count,accuracy=ev['accuracy'],macroF1=ev['macroF1'],loss=ev['loss'],selectionGini=fair['selectionGini'],opportunityGini=fair['feasibleOpportunityAdjustedGini'],virtualSeconds=m['cumulativeVirtualSeconds'],physicalSeconds=physical,selectorMs=m['selectorComputationMs'])
                        profiles={str(p['clientId']):p for p in m['selectorInput']['eligibleClients']};widths=m['criterionUncertaintyWidths']
                        us=[];ls=[];dl=[];drop=miss=0
                        if len(m['participants'])!=len(m['selectedIds']):failures.append(eid+': missing executed outcomes')
                        for participant in m['participants']:
                            key=str(participant['clientId']);p=profiles[key];pred=m['preRoundObservations'][key];w=widths[key]
                            physical_worker+=participant['training']['actualTrainingMs']/1000
                            base=pred['baseEstimatedSeconds'];observed=pred['estimatedTime'];nominal=participant['durationInputMs']/1000/p['cpu'];effective=participant['simulation']['virtualTrainingSeconds']
                            baseprob=(p['completionCount']+1)/(p['selectionCount']+2);prob=pred['reliability'];outcome=int(participant['accepted'])
                            event=obs_events[(count-1)*cfg['totalClients']+p['clientId']]
                            satprob=baseprob*(1+event['reliabilityRelativeDraw']);n_time=len(p['timeResiduals']);n_rel=len(p['reliabilityResiduals'])
                            drop+=int(bool(participant['simulation'].get('dropoutEvent')));miss+=int(participant['status']=='TIMEOUT')
                            calibration.row(experiment=eid,**meta,round=count,client=key,baseTime=base,observedTime=observed,nominalTime=nominal,effectiveTime=effective,
                                physicalWorkerSeconds=participant['training']['actualTrainingMs']/1000,**time_decomposition(observed,base,nominal,effective),timeRelativeError=abs(effective-observed)/max(1e-9,observed),
                                baseAcceptance=baseprob,observedAcceptance=prob,injectedAcceptanceError=prob-baseprob,nominalTimeRelativeDraw=event['timeRelativeDraw'],nominalReliabilityRelativeDraw=event['reliabilityRelativeDraw'],
                                probabilityClipped=satprob<0 or satprob>1,accepted=outcome,brier=(outcome-prob)**2,dropoutTriggered=bool(participant['simulation'].get('dropoutEvent')),deadlineFailure=participant['status']=='TIMEOUT',
                                timeWidth=w['estimatedTime'],reliabilityWidth=w['reliability'],timeHistory=n_time,reliabilityHistory=n_rel,timeFallback=run['policy']=='A4' and n_time<5,reliabilityFallback=run['policy']=='A4' and n_rel<5,
                                timeSaturated=w['estimatedTime']>=.45,reliabilitySaturated=w['reliability']>=.45,timeSupportCovered=max(1e-9,observed*(1-w['estimatedTime']))<=effective<=observed*(1+w['estimatedTime']),
                                reliabilitySupportCovered=max(0,prob-w['reliability'])<=outcome<=min(1,prob+w['reliability']))
                            bin_key=(*meta.values(),min(9,int(prob*10)));v=calbins[bin_key];v[0]+=1;v[1]+=prob;v[2]+=outcome
                            q=moments[tuple(meta.values())];signed=effective-observed;q['n']+=1
                            for field,value in dict(signedError=signed,squaredError=signed*signed,absoluteError=abs(signed),relativeError=abs(signed)/max(1e-9,observed),
                                brier=(outcome-prob)**2,timeWidth=w['estimatedTime'],reliabilityWidth=w['reliability'],
                                absoluteInjectedTimeError=abs(observed-base),absoluteHistoricalError=abs(nominal-base),absoluteJitterEffect=abs(effective-nominal),
                                probabilityClipped=satprob<0 or satprob>1,timeFallback=run['policy']=='A4' and n_time<5,reliabilityFallback=run['policy']=='A4' and n_rel<5,
                                timeSaturated=w['estimatedTime']>=.45,reliabilitySaturated=w['reliability']>=.45,timeHistory=n_time,reliabilityHistory=n_rel).items():q[field]+=value
                            us.append(pred['learningUtility']);ls.append(participant['training']['trainingLoss'])
                            if pred['previousLoss'] is not None:dl.append(participant['training']['trainingLoss']-pred['previousLoss'])
                        selected+=len(m['selectedIds']);accepted+=len(m['acceptedIds']);deadlines+=miss;dropouts+=drop
                        cd=class_diagnostics(manifest,set(m['selectedIds']));coverage.append(cd['selectedClassCoverage'])
                        if cd['selectedClassEntropy'] is not None:entropies.append(cd['selectedClassEntropy'])
                        utilities.extend(us);losses.extend(ls)
                        replay=online.get((eid,count,run['policy'])) if run['policy']!='A1' else None
                        if count in c['mechanismRounds']:
                            if not (folder/f'mechanism-cache/online/{eid}-r{count:04d}.json').exists():missing_cache.append(eid+':'+str(count))
                            if run['policy']=='A1':replay=dict(changedSelected=0,boundaryMargin=None,scoreSeparation=None)
                        if replay:changed.append(replay['changedSelected'])
                        decision.row(experiment=eid,**meta,round=count,available=len(m['eligibleIds']),feasible=m['feasibleCandidateCount'],missingOutcomeObservations=len(m['eligibleIds'])-len(m['participants']),selected=len(m['selectedIds']),accepted=len(m['acceptedIds']),completionRate=len(m['acceptedIds'])/len(m['selectedIds']) if m['selectedIds'] else None,
                            deadlineMisses=miss,dropoutTriggered=drop,meanObservedUtility=stats.mean(us) if us else None,meanObservedTrainingLoss=stats.mean(ls) if ls else None,
                            changeFromLastObservedLoss=stats.mean(dl) if dl else None,selectedClassCoverage=cd['selectedClassCoverage'],selectedClassEntropy=cd['selectedClassEntropy'],selectedClassCounts=json.dumps(cd['selectedClassCounts']),
                            proxyAccuracyGain=ev['accuracy']-previous if previous is not None else None,changedSelectedVsA1=replay['changedSelected'] if replay else None,
                            boundaryMargin=replay['boundaryMargin'] if replay else None,scoreSeparation=replay['scoreSeparation'] if replay else None)
                        previous=ev['accuracy'];final=m
                    if status!='COMPLETED' or count!=cfg['rounds']:
                        failures.append(eid+': '+status+' '+str(error));continue
                    if snapshot['round']!=count:failures.append(eid+': snapshot mismatch')
                    identity=(snapshot['initialModelStateHash'],manifest['hashes']['partitions.npz'],trace_hash)
                    key=(run['alpha'],run['partition'],run['seed'])
                    if key in pair_identity and pair_identity[key]!=identity:failures.append(eid+': paired initialization/partition/true-environment trace changed')
                    pair_identity[key]=identity
                    ev=final['evaluation'];fair=final['fairness'];support=[sum(p['labelHistogram'][j] for p in manifest['clients']) for j in range(7)]
                    minority=sorted(range(7),key=lambda j:(support[j],j))[:2]
                    for j,value in enumerate(ev['perClassRecall']):recalls.row(experiment=eid,**meta,classId=j,recall=value,trainingSupport=support[j],minority=j in minority)
                    runs.append(dict(experiment=eid,**meta,accuracy=ev['accuracy'],macroF1=ev['macroF1'],loss=ev['loss'],minorityRecall=stats.mean(ev['perClassRecall'][j] for j in minority),
                        tailAccuracySD=stats.stdev(acc[-10:]) if len(acc)>1 else None,maximumAccuracyDrawdown=maximum_drawdown(acc),
                        roundsToTarget=next((i for i,a in enumerate(acc,1) if a>=cfg['targetAccuracy']),None),completionRate=accepted/selected if selected else None,
                        acceptedSelectedRatio=accepted/selected if selected else None,deadlineMisses=deadlines,dropoutTriggered=dropouts,virtualSeconds=final['cumulativeVirtualSeconds'],simulatedOnlySeconds=simulated_only,serverOverheadSeconds=server_overhead,physicalSeconds=physical,physicalWorkerSeconds=physical_worker,selectorMs=selector,
                        selectionGini=fair['selectionGini'],opportunityGini=fair['feasibleOpportunityAdjustedGini'],feasibleSelectionCoverage=fair['feasibleSelectionCoverage'],maxStaleness=fair['maxFeasibleSelectionStaleness'],
                        participationCounts={str(p['clientId']):p['selectionCount'] for p in snapshot['clients']},
                        meanSelectedUtility=stats.mean(utilities) if utilities else None,meanObservedTrainingLoss=stats.mean(losses) if losses else None,
                        meanSelectedClassCoverage=stats.mean(coverage),meanSelectedClassEntropy=stats.mean(entropies) if entropies else None,meanChangedVsA1=stats.mean(changed) if changed else None,
                        initialModelHash=identity[0],partitionHash=identity[1],scenarioTraceHash=trace_hash,observationTraceHash=run['observationTraceHash']))
    finally:
        for f in (trajectory,calibration,decision,recalls):f.close()
    analyses=contrasts(runs,c)
    expected=len(c['policies'])*len(c['alphas'])*len(c['scenarios'])*len(c['partitionSeeds'])*len(c['trainingSeeds'])
    expected_cells={(policy,a,u,p,s) for policy in c['policies'] for a in c['alphas'] for u in c['scenarios'] for p in c['partitionSeeds'] for s in c['trainingSeeds']}
    actual={(r['policy'],r['alpha'],r['scenario'],r['partition'],r['seed']) for r in runs}
    integrity=dict(passed=not failures and not missing_cache and not analyses['duplicateConditions'] and actual==expected_cells,
        completedResearchRuns=len(runs),expectedResearchRuns=expected,anomalies=failures,missingMechanismStates=missing_cache,missingConditions=len(expected_cells-actual),
        checks=['contiguous commits','final-only test','pure fuzzy policies','paired initial/data/true traces across scenarios','observation trace hashes','past-state replay consistency'])
    csv=CSV(folder,'final-run-results.csv',['experiment','policy','alpha','scenario','partition','seed',*METRICS,'roundsToTarget','acceptedSelectedRatio','deadlineMisses','dropoutTriggered','serverOverheadSeconds','meanSelectedUtility','meanObservedTrainingLoss','meanSelectedClassCoverage','meanSelectedClassEntropy','meanChangedVsA1'])
    for r in runs:csv.row(**r)
    csv.close()
    pairs=CSV(folder,'paired-condition-effects.csv',['policy','metric','alpha','scenario','partition','seed','effect'])
    for r in analyses['seedPairs']:pairs.row(**r)
    pairs.close()
    clusters=CSV(folder,'partition-hypothesis-effects.csv',['hypothesis','policy','metric','role','partition','effect'])
    for r in list(analyses['primary'].values())+list(analyses['secondary'].values()):
        for p in r['partitionEffects']:clusters.row(**{k:r[k] for k in ('hypothesis','policy','metric','role')},**p)
    clusters.close()
    bins=[dict(policy=k[0],alpha=k[1],scenario=k[2],partition=k[3],seed=k[4],bin=k[5],n=v[0],predicted=v[1]/v[0],observed=v[2]/v[0]) for k,v in sorted(calbins.items())]
    uncertainty=[]
    for key,q in sorted(moments.items()):
        n=q['n'];means={name:q[name]/n for name in q if name!='n'}
        uncertainty.append(dict(policy=key[0],alpha=key[1],scenario=key[2],partition=key[3],seed=key[4],observedSelectedClients=int(n),
            MAE=means['absoluteError'],RMSE=math.sqrt(means['squaredError']),bias=means['signedError'],
            errorVariance=max(0,means['squaredError']-means['signedError']**2),meanRelativeError=means['relativeError'],
            brier=means['brier'],meanTimeWidth=means['timeWidth'],meanReliabilityWidth=means['reliabilityWidth'],
            meanAbsoluteInjectedError=means['absoluteInjectedTimeError'],meanAbsoluteHistoricalError=means['absoluteHistoricalError'],meanAbsoluteJitterEffect=means['absoluteJitterEffect'],
            probabilityClippingFrequency=means['probabilityClipped'],timeFallbackFrequency=means['timeFallback'],reliabilityFallbackFrequency=means['reliabilityFallback'],
            timeSaturationFrequency=means['timeSaturated'],reliabilitySaturationFrequency=means['reliabilitySaturated'],meanTimeHistory=means['timeHistory'],meanReliabilityHistory=means['reliabilityHistory'],
            scope='Selected/executed only; relative errors divide by max(observed prediction,epsilon); no nominal confidence claim'))
    associations=[]
    for policy in c['policies']:
        for a in c['alphas']:
            for u in c['scenarios']:
                for metric in ('meanSelectedClassEntropy','meanSelectedUtility','meanChangedVsA1','completionRate'):
                    group=defaultdict(list)
                    for r in runs:
                        if (r['policy'],r['alpha'],r['scenario'])==(policy,a,u) and r[metric] is not None:group[r['partition']].append(r)
                    xy=[(stats.mean(r[metric] for r in rows),stats.mean(r['accuracy'] for r in rows)) for rows in group.values() if len(rows)==len(c['trainingSeeds'])]
                    corr=float(spearmanr([x for x,y in xy],[y for x,y in xy]).statistic) if len(xy)>2 and len({x for x,y in xy})>1 and len({y for x,y in xy})>1 else None
                    associations.append(dict(policy=policy,alpha=a,scenario=u,predictor=metric,independentPartitions=len(xy),exploratorySpearman=corr,scope='Association between partition means; no p-value, causal mediation or unselected outcome claim'))
    result=dict(status='COMPLETED' if integrity['passed'] else 'INCOMPLETE',integrity=integrity,protocol=c,analysis=analyses,runs=runs,
        selectedOnlyCalibrationBins=bins,uncertaintyDiagnostics=uncertainty,exploratoryAssociations=associations,mechanismScope='Selected/executed outcomes only. Local training loss is not marginal contribution; replay alternative clients have no observed counterfactual learning outcome.')
    atomic(folder/'final-robustness-results.json',result);atomic(folder/'integrity-report.json',integrity)
    if integrity['passed']:immutable(folder/'mechanism-evidence-index.json',dict(files=files,protocolHash=digest(c)))
    lines=['# Final fuzzy uncertainty robustness and mechanism study','',f"Evidence: {result['status']}; {len(runs)}/{expected} research runs.",'',
        '## Does Fuzzy Uncertainty Improve Federated Learning Client Selection?','',
        'Answer requires the predeclared paired partition effects below. Mean differences alone do not establish superiority. A positive H2 denotes reduced relative degradation, even if H1 is negative. Negative and inconclusive results are retained.', '',
        '| Primary A3 Accuracy contrast | Partition mean (absolute) | Adjusted interval | Classification |','| --- | --- | --- | --- |']
    for name,r in analyses['primary'].items():lines.append(f"| {name} | {r['mean']} | {r['interval']} | {r['classification']} |")
    if c.get('smoke'):lines.insert(2,'SMOKE TEST ONLY: synthetic fixture, not Covertype research evidence.\n')
    lines+=['','H1=G(.1,U2); H2=G(.1,U2)-G(.1,U0); H3=H2(.1)-H2(1.0). Practical H1 threshold +.005 absolute (+.5 percentage points). This is not a power guarantee or equivalence margin.', '',
        '## Partition-aware inference','',
        'Average the two paired training-seed effects within each partition before forming contrasts. Six assignments are the inferential units; alpha/noise repeats preserve dependence. Primary H1-H3 use Bonferroni simultaneous two-sided partition-t intervals (family alpha .05). Conditional-effect/A4/other-metric intervals are exploratory. All partition effects and leave-one-partition-out means are exported. Six clusters, fixed shared seeds and previously inspected test examples limit inference. Zero empirical SD does not establish certainty. No equivalence claim is evaluated.', '',
        '## Mechanism chain and limits','',
        'M1: mechanism-ranking/widths CSVs report paired fixed-state width effects, margins, score separation, ties, caps, endpoint clipping, cold start and fallback. M5 historical replay perturbs timing, reliability or both under U0/U1/U2 without training. Across scenarios feasibility may change; common-candidate correlations and feasible-pool overlap identify that distinction.', '',
        'M2: observation-calibration.csv separates base historical forecast error, injected observation error, actual realized clipping, effective simulated jitter, physical worker time, dropout, deadlines and acceptance. Reliability targets accepted given selected/executed. Only selected outcomes are calibrated. TFN support coverage is not confidence coverage. Nominal relative draws are paired; absolute errors can differ when policies acquire different histories/bases.', '',
        'M3/M4: decision-quality.csv joins actual selected-client utility, training-only label coverage/entropy, observed post-execution training loss and accepted rates with subsequent proxy change. These are observed outcomes, not unbiased learning contributions of unselected clients. Mechanism associations are exploratory and do not establish mediation. Final learning/fairness/efficiency comparisons use paired end-to-end runs.', '',
        '## Integrity and incompleteness','',json.dumps(integrity,indent=2),'',
        '## Reproducibility','',
        'See preregistration.json, planned-matrix.json, policy-lock.json, observation-traces/, source/build/runtime identities, completed checkpoint identities and mechanism-evidence-index.json. Only final-round checkpoints provide test metrics. All conditions/failed states remain visible. This is the final planned training study; subsequent work is research synthesis, not automatic tuning.', '']
    atomic(folder/'final-robustness-report.md','\n'.join(lines))
    from final_robustness_plots import generate_plots
    generate_plots(folder,result)
    return result
