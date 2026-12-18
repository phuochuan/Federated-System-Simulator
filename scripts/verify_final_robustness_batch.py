"""Read-only final-study verification; no model training or test evaluation."""
import json
from pathlib import Path
import sqlite3
from fuzzy_uncertainty_workflow import ROOT,contains,digest
from final_robustness_workflow import validate_protocol,design,sha
from final_robustness_mechanisms import read_cache
from resume_frozen_e3 import verify_frozen_files


def verify(folder):
    folder=Path(folder).resolve();verify_frozen_files(folder)
    c=json.loads((folder/'protocol.json').read_text());validate_protocol(c)
    state=json.loads((folder/'batch-manifest.json').read_text());runtime=json.loads((folder/'runtime-identity.json').read_text())
    registered=json.loads((folder/'preregistration.json').read_text())
    if registered['protocolHash']!=digest(c) or registered['matrixHash']!=digest(design(c)):raise RuntimeError('Predeclared protocol/matrix mismatch')
    report=json.loads((folder/'integrity-report.json').read_text())
    if not report['passed']:raise RuntimeError('Incomplete/failed integrity report')
    identities={};seen=set();total=0
    with sqlite3.connect((folder/'experiments.db').as_uri()+'?mode=ro',uri=True) as db:
        db.execute('BEGIN')
        for run in state['runs'].values():
            cfg=run['config'];eid=cfg['experimentId'];row=db.execute('SELECT status,config,snapshot FROM experiments WHERE id=?',(eid,)).fetchone()
            if not row or row[0]!='COMPLETED' or not contains(json.loads(row[1]),cfg):raise RuntimeError('Completed config identity mismatch')
            snapshot=json.loads(row[2]);n,lo,hi=db.execute('SELECT count(*),min(round_id),max(round_id) FROM rounds WHERE experiment_id=?',(eid,)).fetchone()
            if n!=cfg['rounds'] or lo!=1 or hi!=n or snapshot['round']!=n:raise RuntimeError('Round/snapshot continuity mismatch')
            if cfg['provenance']['runtimeIdentity']!=runtime:raise RuntimeError('Runtime identity mismatch')
            total+=n
            checkpoint=(ROOT/snapshot['checkpointPath']).resolve();receipt=checkpoint.with_suffix('.response.json')
            if not checkpoint.is_relative_to(ROOT):raise RuntimeError('Checkpoint escapes workspace')
            identity=json.loads((folder/'completed-artifact-identities'/(eid+'.json')).read_text())
            if identity['configHash']!=digest(cfg) or sha(checkpoint)!=identity['checkpointSHA256'] or sha(receipt)!=identity['receiptSHA256']:raise RuntimeError('Checkpoint/receipt corruption')
            obs=ROOT/run['observationTracePath']
            if sha(obs)!=run['observationTraceHash']:raise RuntimeError('Observation trace corruption')
            actual=None
            for round_id,text in db.execute('SELECT round_id,metrics FROM rounds WHERE experiment_id=? ORDER BY round_id',(eid,)):
                m=json.loads(text);actual=m
                expected='test' if not run['stage'].startswith('AUDIT') and round_id==n else 'proxy'
                if m['evaluationSplit']!=expected or m['trajectoryEvaluationSplit']!='proxy':raise RuntimeError('Evaluation leakage')
            if run['stage'].startswith('AUDIT'):continue
            if run['policy'] not in c['policies']:raise RuntimeError('Unexpected training policy')
            cell=(run['alpha'],run['partition'],run['scenario'],run['seed'],run['policy'])
            if cell in seen:raise RuntimeError('Duplicate research condition')
            seen.add(cell)
            manifest=json.loads((ROOT/cfg['manifestPath']/'manifest.json').read_text())
            key=(run['alpha'],run['partition'],run['seed']);value=(snapshot['initialModelStateHash'],manifest['hashes']['partitions.npz'],actual['scenarioTraceHash'])
            if key in identities and identities[key]!=value:raise RuntimeError('Unpaired true environment/data/model')
            identities[key]=value
            for r in c['mechanismRounds']:read_cache(folder/f'mechanism-cache/online/{eid}-r{r:04d}.json')
    expected={(r['alpha'],r['partition'],r['scenario'],r['seed'],r['policy']) for r in design(c)}
    if seen!=expected:raise RuntimeError('Incomplete final matrix')
    index=json.loads((folder/'mechanism-evidence-index.json').read_text())
    if index['protocolHash']!=digest(c):raise RuntimeError('Mechanism protocol mismatch')
    for record in index['files']:
        path=folder/record['path']
        if sha(path)!=record['sha256']:raise RuntimeError('Mechanism evidence changed')
        read_cache(path)
    return dict(status='PASS',researchRuns=len(seen),researchRounds=len(seen)*c['rounds'],totalCommittedRounds=total)


if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('folder',type=Path)
    print(json.dumps(verify(parser.parse_args().folder),indent=2))
