"""Final predeclared factorial study; production selection and recovery are reused."""
import datetime
import hashlib
import itertools
import json
import os
from pathlib import Path
import shutil
import sqlite3
import statistics
import sys
import threading
import time
import traceback

from fuzzy_uncertainty_workflow import ROOT,Workflow,BudgetReached,api,atomic,digest,immutable,transient
from controlled_fuzzy_ablation import ControlledStudy,partition_inventory
from resume_frozen_e3 import prevent_idle_sleep,verify_frozen_files
from research_watchdog import run_lock

POLICIES=('A1','A3','A4')


def validate_protocol(c):
    if c['protocolVersion']!='final-fuzzy-robustness-v1' or c['studyStage']!='robustness':raise ValueError('Wrong final protocol')
    if c['policies']!=list(POLICIES) or c['scenarios']!=['U0','U1','U2']:raise ValueError('Exactly A1/A3/A4 and U0/U1/U2 required')
    if c['weights']!=dict(estimatedTime=.4,reliability=.35,learningUtility=.25):raise ValueError('Frozen weights changed')
    if c['widthSettings']!=dict(uncertaintyFallback=.1,uncertaintyMax=.45,calibrationMinHistory=5,calibrationWindow=32,calibrationQuantile=.8):raise ValueError('Frozen width settings changed')
    if c['training']!=dict(architecture='mlp_54_256_128_7',aggregation='fedavg',localEpochs=1,batchSize=32,learningRate=.01):raise ValueError('Frozen training changed')
    if c['splitSeed']!=42 or c['totalClients']!=100 or c['selectedPerRound']!=5 or c['torchThreads']!=1:raise ValueError('Frozen FL controls changed')
    if not c['timingUncertainty'] or not c['reliabilityUncertainty'] or c['noiseDefinition']!='observation-v1' or c['scenario']!='U0':raise ValueError('Observation controls changed')
    if c['reliabilityTarget']!='accepted-given-selected-executed-v1':raise ValueError('Reliability target changed')
    a=c['analysis']
    if (a['primaryPolicy'],a['control'],a['secondaryPolicy'],a['primaryMetric'],a['practicalAccuracyGain'],a['familyAlpha'])!=('A3','A1','A4','accuracy',.005,.05):raise ValueError('Hypothesis family changed')
    expected=dict(H1='G_A3(0.1,U2)',H2='G_A3(0.1,U2)-G_A3(0.1,U0)',H3='[G_A3(0.1,U2)-G_A3(0.1,U0)]-[G_A3(1.0,U2)-G_A3(1.0,U0)]')
    if a['hypotheses']!=expected or a['multiplicity']!='Bonferroni simultaneous two-sided partition-t intervals for H1/H2/H3':raise ValueError('Predeclared contrasts/multiplicity changed')
    for key in ('partitionSeeds','trainingSeeds','alphas','mechanismRounds'):
        if not c[key] or len(c[key])!=len(set(c[key])):raise ValueError('Empty/duplicate axis '+key)
    for key in ('runBudget','roundBudget','retryBudget'):
        if type(c[key]) is not int or c[key]<0:raise ValueError('Invalid budget')
    if not 1<=c['historicalReplayStates']<=200 or any(r<1 or r>c['rounds'] for r in c['mechanismRounds']):raise ValueError('Invalid bounded replay sample')
    if c['dataset']=='covertype':
        if c.get('smoke') or c['alphas']!=[.1,.5,1.] or len(c['partitionSeeds'])!=6 or c['trainingSeeds']!=[42,43] or c['rounds']!=70:raise ValueError('Full Covertype design must contain 324 runs')
    elif c['dataset']!='synthetic' or not c.get('smoke'):raise ValueError('Only explicit synthetic smoke may reduce the matrix')


def inventory(c,output,config_path):
    result=partition_inventory(c,output)
    # This exact file is a prospective design, not a past training assignment.
    relative=Path(config_path).resolve().relative_to(ROOT).as_posix()
    result['evidence']=[row for row in result['evidence'] if row['path']!=relative]
    used={seed for row in result['evidence'] for seed in row['seeds']}
    result.update(previouslyRecorded=sorted(used),conflicts=sorted(set(c['partitionSeeds'])&used))
    return result


def sha(path):
    with Path(path).open('rb') as stream:return hashlib.file_digest(stream,'sha256').hexdigest()


def design(c):
    return [dict(alpha=a,partition=p,scenario=u,seed=s,policy=policy) for a,p,u,s,policy in
        itertools.product(c['alphas'],c['partitionSeeds'],c['scenarios'],c['trainingSeeds'],c['policies'])]


class FinalStudy(ControlledStudy):
    def __init__(self):
        mode=os.environ.get('MINIFLS_FUZZY_MODE','full')
        if mode=='preflight':os.environ['MINIFLS_FUZZY_MODE']='full'
        try:Workflow.__init__(self)
        finally:os.environ['MINIFLS_FUZZY_MODE']=mode
        self.mode=mode;self.partition_cache={};self.noise_cache={}
        validate_protocol(self.config)
        if mode not in ('full','preflight','report-only'):raise ValueError('Final study has no pilot mode')

    def preflight(self):
        c=self.config;n=len(design(c));budget=int(os.environ.get('MINIFLS_FUZZY_RUN_BUDGET',c['runBudget']));rb=int(os.environ.get('MINIFLS_FUZZY_ROUND_BUDGET',c['roundBudget']))
        if budget<0 or rb<0:raise ValueError('Negative budget')
        admitted=min(n,budget or n,(rb//c['rounds']) if rb else n)
        completed=sum(r['status']=='COMPLETED' and not r['stage'].startswith('AUDIT') for r in self.state['runs'].values())
        admitted=min(admitted,n-completed)
        per_round=6*300000+220000;data=len(c['alphas'])*len(c['partitionSeeds'])*160*1024**2
        missing_data=sum(not (self.folder/'partitions'/f'a{a}-p{p}'/'manifest.json').exists() for a in c['alphas'] for p in c['partitionSeeds'])*160*1024**2
        overhead=512*1024**2+4*per_round;reserve=c['minimumFreeDiskGB']*1024**3
        timings=[]
        for path in c['evidenceDatabases']:
            path=ROOT/path
            if path.exists():
                with sqlite3.connect(path.as_uri()+'?mode=ro',uri=True) as db:
                    timings.extend(json.loads(row[0])['wallClockSeconds'] for row in db.execute('SELECT metrics FROM rounds ORDER BY rowid DESC LIMIT 100'))
        median=statistics.median(timings) if timings else None
        result=dict(study='FINAL_PLANNED_TRAINING_STUDY',runs=n,rounds=n*c['rounds'],auditRuns=2,auditRounds=4,
            independentPartitions=len(c['partitionSeeds']),trainingSeedRepeats=len(c['trainingSeeds']),
            maximumAdmittedResearchRuns=admitted,freeDiskGiB=shutil.disk_usage(self.folder).free/1024**3,
            fullEstimatedDiskGiB=(n*c['rounds']*per_round+data+overhead+reserve)/1024**3,
            admissionEstimatedDiskGiB=(admitted*c['rounds']*per_round+missing_data+overhead+reserve)/1024**3,
            storageBounds=dict(perRound=per_round,datasets=data,diagnosticsAndAudit=overhead,protectedReserveGiB=c['minimumFreeDiskGB']),
            memoryPlan='Sequential training; one Uvicorn, Torch thread1, Java heap512MiB; streamed SQLite and bounded replay caches. Plan worker400-2000MiB + coordinator300-900MiB + OS/IDE/mmap cache.',
            sampledRoundMedianSeconds=median,physicalTimingSampleCount=len(timings),
            approximateTrainingHours=None if median is None else median*n*c['rounds']/3600,
            timingLimit='Historical timing sample excludes new dataset preparation/replay/report overhead and future load/sleep effects; no overnight guarantee',
            partitionReservation=json.loads((self.folder/'partition-reservation.json').read_text()))
        atomic(self.folder/'preflight.json',result)
        print(f"[FINAL-PREFLIGHT] {n} research runs / {result['rounds']} rounds; +2x2 audit rounds; full disk={result['fullEstimatedDiskGiB']:.1f} GiB, free={result['freeDiskGiB']:.1f} GiB; admission={admitted} runs.",flush=True)
        return result

    def register(self):
        matrix=design(self.config);path=self.folder/'preregistration.json'
        stamp=json.loads(path.read_text())['registeredAtUTC'] if path.exists() else datetime.datetime.now(datetime.timezone.utc).isoformat()
        immutable(path,dict(protocolHash=digest(self.config),sourceHash=digest(json.loads((self.folder/'source-identity.json').read_text())),
            matrixHash=digest(matrix),plannedRuns=len(matrix),plannedRounds=len(matrix)*self.config['rounds'],
            registeredAtUTC=stamp,hypotheses=self.config['analysis'],policies=self.config['policies'],
            historicalInputSHA256=sha(ROOT/self.config['historicalReplayInputs']) if (ROOT/self.config['historicalReplayInputs']).is_file() else None,
            noFurtherTuning=True,priorTestPoolInspected=True,inference='Partition assignments, conditional on shared fixed exogenous/model seeds; repeated seeds/conditions are not independent samples'))
        immutable(self.folder/'planned-matrix.json',matrix)

    def experiment(self,stage,policy,scenario,seed,alpha=None,partition=None,rounds=None):
        if policy not in POLICIES:raise ValueError('Only A1/A3/A4 may train')
        run=super().experiment('FULL' if stage=='ROBUSTNESS' else stage,policy,scenario,seed,alpha,partition,rounds)
        c=run['config'];key=(scenario,seed,c['rounds'])
        if key not in self.noise_cache:
            path=self.folder/'observation-traces'/f"{scenario}-s{seed}-r{c['rounds']}.json"
            identity=self.folder/'observation-trace-identities'/f"{scenario}-s{seed}-r{c['rounds']}.json"
            expected=dict(scenario=scenario,seed=seed,rounds=c['rounds'],clients=c['totalClients'],timing=True,reliability=True)
            if path.exists():
                saved=json.loads(identity.read_text())
                if saved['sha256']!=sha(path) or saved['parameters']!=expected:raise RuntimeError('Observation trace integrity mismatch')
            else:
                atomic(path,api(self.base,'/research/final-robustness/observation-trace',c))
                immutable(identity,dict(sha256=sha(path),parameters=expected))
            self.noise_cache[key]=(path.relative_to(ROOT).as_posix(),sha(path))
        path,hashed=self.noise_cache[key]
        if 'observationTraceHash' in run and (run['observationTraceHash']!=hashed or run['observationTracePath']!=path):raise RuntimeError('Run observation trace identity changed')
        run.update(observationTracePath=path,observationTraceHash=hashed)
        return run

    def run(self,run):
        super().run(run)
        if not run['stage'].startswith('AUDIT'):
            from final_robustness_mechanisms import collect_run
            collect_run(self,run)

    def report(self):
        from final_robustness_analysis import generate
        previous=self.stage;self.stage='REPORT';self.status()
        done=threading.Event()
        def heartbeat():
            while not done.wait(15):print('[FINAL-REPORT] Streaming partition contrasts and mechanism evidence; no training.',flush=True)
        thread=threading.Thread(target=heartbeat,daemon=True);thread.start()
        try:return generate(self)
        finally:done.set();thread.join(timeout=2);self.stage=previous

    def execute(self):
        verify_frozen_files(self.folder);self.register();p=self.preflight()
        if self.mode=='preflight':self.status(workflowStatus='PREFLIGHT_COMPLETED',nextResumeAction='review storage and choose explicit admission budget');return
        if self.mode=='report-only':self.report();self.status(workflowStatus='REPORT_ONLY_COMPLETED');return
        self.status(workflowStatus='RUNNING',lastError=None)
        if p['freeDiskGiB']<p['admissionEstimatedDiskGiB']:raise RuntimeError('Insufficient disk for final matrix admission and protected reserve; use a smaller budget or add capacity; protocol stays324 runs')
        self.ready()
        immutable(self.folder/'policy-lock.json',dict(protocolHash=digest(self.config),runtime=self.runtime,policies=list(POLICIES),
            noiseDefinition='observation-v1',analysis=self.config['analysis'],rule='All three retained; no test-driven tuning or promotion'))
        self.audit()
        from final_robustness_mechanisms import collect_historical
        self.stage='OFFLINE';collect_historical(self)
        self.stage='ROBUSTNESS'
        runs=[self.experiment('ROBUSTNESS',r['policy'],r['scenario'],r['seed'],r['alpha'],r['partition']) for r in design(self.config)]
        self.status()
        for run in runs:self.run(run)
        result=self.report()
        if not result['integrity']['passed']:raise RuntimeError('Final-study integrity/mechanism completeness failed; preserve evidence')
        self.status(workflowStatus='COMPLETED',nextResumeAction='research synthesis; no further training study scheduled')
        self.report();atomic(self.folder/'completion.json',dict(status='COMPLETED',mode='full',time=time.time()))


def main():
    study=FinalStudy()
    try:
        with run_lock(study.folder/'workflow.lock'),prevent_idle_sleep():study.execute()
        return 0
    except BudgetReached:
        study.status(workflowStatus='BUDGET_REACHED',nextResumeAction='rerun same frozen matrix and budget');study.report();return 0
    except Exception as error:
        traceback.print_exc();retry=transient(str(error))
        study.status(workflowStatus='RETRYABLE_FAILURE' if retry else 'BLOCKED',lastError=str(error),nextResumeAction='inspect error; preserve all evidence')
        try:study.report()
        except Exception:traceback.print_exc()
        return 75 if retry else 20


if __name__=='__main__':sys.exit(main())
