"""Synthetic full-factorial smoke through the actual IntelliJ Java entry point."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import time
import uuid
import psutil

from fuzzy_uncertainty_workflow import ROOT,atomic
from final_robustness_analysis import contrasts
from resume_frozen_e3 import prevent_idle_sleep
from verify_final_robustness_batch import verify
from verify_fuzzy import free_port,get
from verify_fuzzy_recovery import stop_tree,wait_health


def main():
    folder=ROOT/'artifacts/final-robustness-smoke'/uuid.uuid4().hex[:10];folder.mkdir(parents=True)
    c=json.loads((ROOT/'configurations/fuzzy-robustness-final.json').read_text())
    c.update(smoke=True,dataset='synthetic',partitionSeeds=[3000000+int(folder.name[:6],16)],trainingSeeds=[42],rounds=3,
        mechanismRounds=[1,3],historicalReplayStates=2,historicalReplayInputs=(folder/'absent-input.jsonl').relative_to(ROOT).as_posix(),
        evidenceDatabases=[],minimumFreeDiskGB=.05,readinessSeconds=90,recoverySeconds=120,restartDelaySeconds=1)
    path=folder/'config.json';atomic(path,c)
    java_port,worker_port=free_port(),free_port();base=f'http://127.0.0.1:{java_port}';worker_base=f'http://127.0.0.1:{worker_port}'
    jar=ROOT/'ferderatedsystem/build/libs/ferderatedsystem-0.0.1-SNAPSHOT.jar'
    flags={'creationflags':subprocess.CREATE_NO_WINDOW} if os.name=='nt' else {};env=dict(os.environ,PYTHONUTF8='1',MINIFLS_LOG_LEVEL='WARN')
    worker=launcher=None
    def command(budget=0,mode='run',url=worker_base):
        return ['java','-Xmx128m','-Dloader.main=com.huanphan.ferderatedsystem.ControlledAblationIdeLauncher','-cp',str(jar),
            'org.springframework.boot.loader.launch.PropertiesLauncher','--stage=robustness',f'--mode={mode}',f'--config={path}',
            f'--output-root={folder/"research"}',f'--server-port={java_port}',f'--worker-url={url}',f'--run-budget={budget}','--round-budget=0']
    def phase(name,budget=0,mode='run',inject=False):
        nonlocal launcher
        with (folder/(name+'.log')).open('w',encoding='utf-8') as log:
            launcher=subprocess.Popen(command(budget,mode),cwd=ROOT,env=env,stdout=log,stderr=log,**flags)
            killed=False;deadline=time.monotonic()+600
            while launcher.poll() is None:
                assert time.monotonic()<deadline,f'{name}: timed out; {folder}'
                if inject and not killed:
                    pointer=folder/'research/active-batch.json'
                    if pointer.exists():
                        p=Path(json.loads(pointer.read_text())['folder']);dbpath=p/'experiments.db'
                        if dbpath.exists():
                            with sqlite3.connect(dbpath.as_uri()+'?mode=ro',uri=True) as db:
                                partial=db.execute("SELECT id FROM experiments WHERE status='RUNNING' AND json_extract(snapshot,'$.round')>=1 AND json_extract(snapshot,'$.round')<json_extract(config,'$.rounds')").fetchall()
                            if partial:
                                servers=[p for p in psutil.Process(launcher.pid).children(recursive=True) if p.name().lower() in ('java','java.exe') and 'coordinator.jar' in ' '.join(p.cmdline())]
                                if servers:servers[0].kill();killed=True
                time.sleep(.02 if inject else .2)
            code=launcher.returncode;launcher=None
            assert code==0,f'{name} exit {code}; {folder}'
            if inject:assert killed,'Did not reach an interrupted round'
        if worker:assert worker.poll() is None and get(worker_base,'/health')['status']=='ok','Manual worker was stopped'
        return Path(json.loads((folder/'research/active-batch.json').read_text())['folder'])
    with (folder/'worker.log').open('w',encoding='utf-8') as wlog:
        try:
            batch=phase('preflight',mode='preflight')
            with sqlite3.connect(batch/'experiments.db') as db:assert db.execute('SELECT count(*) FROM experiments').fetchone()[0]==0
            worker=subprocess.Popen([sys.executable,'-m','uvicorn','minifls.api:app','--host','127.0.0.1','--port',str(worker_port)],cwd=ROOT,env=env,stdout=wlog,stderr=wlog,**flags)
            wait_health(worker_base,worker)
            phase('budget',budget=1)
            assert json.loads((batch/'status.json').read_text())['workflowStatus']=='BUDGET_REACHED'
            phase('full',inject=True)
            verified=verify(batch);assert verified['researchRuns']==27 and verified['totalCommittedRounds']==85
            lock=(batch/'preregistration.json').read_bytes();policy=(batch/'policy-lock.json').read_bytes()
            phase('reuse');phase('reports',mode='report-only')
            assert (batch/'preregistration.json').read_bytes()==lock and (batch/'policy-lock.json').read_bytes()==policy
            assert verify(batch)==verified
            results=json.loads((batch/'final-robustness-results.json').read_text())
            assert set(results['analysis']['primary'])=={'H1','H2','H3'}
            assert all(r['independentPartitions']==1 for r in results['analysis']['primary'].values())
            assert len(results['uncertaintyDiagnostics'])==27
            assert len(list((batch/'figures').glob('*.png')))==13
            # Corrupted cache/checkpoint evidence fails the no-worker verifier.
            cache=next((batch/'mechanism-cache/online').glob('*.json'));original=cache.read_bytes();cache.write_bytes(original+b' ')
            try:
                try:verify(batch)
                except RuntimeError as error:assert 'Mechanism evidence changed' in str(error)
                else:raise AssertionError('Changed mechanism evidence accepted')
            finally:cache.write_bytes(original)
            atomic(folder/'summary.json',dict(verified,batch=str(batch),checks=['actual IDE/manual worker','27 factorial synthetic runs +2 audits',
                'no training in preflight','budget/resume','Java crash inside round','no duplicate commits','final-only test','paired environment/model/partition',
                'U0/U1/U2 only, A1/A3/A4 only','channel-only read-only replay','mechanism cache integrity','no completed retraining','report-only','13 figures']))
            print('Final robustness smoke PASS:',folder,flush=True)
        finally:stop_tree(launcher);stop_tree(worker)


if __name__=='__main__':
    with prevent_idle_sleep():main()
