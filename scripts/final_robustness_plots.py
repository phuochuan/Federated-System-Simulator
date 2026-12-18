"""Read-only, standalone PNG/SVG figures for the final study."""
from collections import defaultdict
import csv
from pathlib import Path
import statistics


def rows(folder,name):
    path=folder/name
    if path.exists():
        with path.open(encoding='utf-8',newline='') as f:yield from csv.DictReader(f)


def generate_plots(folder,result):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    folder=Path(folder);dest=folder/'figures';dest.mkdir(exist_ok=True)
    def save(name,title,draw):
        fig,ax=plt.subplots(figsize=(8.5,5));ax.set_title(title);draw(ax)
        if not ax.has_data():ax.text(.5,.5,'Insufficient evidence',ha='center',transform=ax.transAxes)
        if ax.get_legend_handles_labels()[0]:ax.legend(fontsize=7)
        fig.tight_layout();fig.savefig(dest/(name+'.png'),dpi=180);fig.savefig(dest/(name+'.svg'));plt.close(fig)
    def curves(ax,metric,ylabel,xmetric='round'):
        groups=defaultdict(list)
        for row in rows(folder,'learning-trajectories.csv'):
            groups[(row['policy'],row['scenario'],int(row['round']))].append((float(row[xmetric]),float(row[metric])))
        for policy,scenario in sorted({(k[0],k[1]) for k in groups}):
            steps=sorted(k[2] for k in groups if k[:2]==(policy,scenario))
            ax.plot([statistics.mean(x for x,y in groups[(policy,scenario,r)]) for r in steps],
                [statistics.mean(y for x,y in groups[(policy,scenario,r)]) for r in steps],label=policy+'/'+scenario)
        ax.set(xlabel='Round' if xmetric=='round' else 'Cumulative virtual seconds (includes measured server overhead)',ylabel=ylabel)
    save('accuracy-rounds','Proxy accuracy trajectories (condition means)',lambda ax:curves(ax,'accuracy','Accuracy'))
    save('macro-f1-rounds','Proxy Macro-F1 trajectories',lambda ax:curves(ax,'macroF1','Macro-F1'))
    save('selection-gini-rounds','Population selection Gini trajectories',lambda ax:curves(ax,'selectionGini','Selection Gini'))
    save('accuracy-virtual-time','Accuracy versus virtual time',lambda ax:curves(ax,'accuracy','Proxy accuracy','virtualSeconds'))
    def noise(ax,gain):
        analyses=result['analysis']['conditionalEffects']
        for policy in ('A3','A4'):
            for alpha in result['protocol']['alphas']:
                vals=[analyses[f'{policy}/accuracy/a{alpha}/{u}']['mean'] for u in ('U0','U1','U2')]
                if all(v is not None for v in vals):ax.plot(range(3),[100*v for v in vals],marker='o',label=f'{policy}-A1 alpha={alpha}')
        ax.axhline(0,color='black',lw=.7);ax.set(xticks=range(3),xticklabels=['U0','U1','U2'],ylabel='Paired accuracy gain (percentage points)')
    save('accuracy-gain-noise','Conditional uncertainty benefit (partition means)',lambda ax:noise(ax,True))
    def accuracy_noise(ax):
        groups=defaultdict(list)
        for r in result['runs']:groups[(r['policy'],r['alpha'],r['scenario'])].append(r['accuracy'])
        for policy in result['protocol']['policies']:
            for alpha in result['protocol']['alphas']:
                if all((policy,alpha,u) in groups for u in ('U0','U1','U2')):
                    ax.plot(range(3),[statistics.mean(groups[(policy,alpha,u)]) for u in ('U0','U1','U2')],marker='.',label=f'{policy} alpha={alpha}')
        ax.set(xticks=range(3),xticklabels=['U0','U1','U2'],ylabel='Final test accuracy')
    save('accuracy-noise','Final accuracy by heterogeneity and observation noise',accuracy_noise)
    def primary(ax):
        for i,(name,r) in enumerate(result['analysis']['primary'].items()):
            if r['mean'] is None:continue
            ax.scatter(100*r['mean'],i,label=name)
            if r['interval']:ax.plot([100*x for x in r['interval']],[i,i])
        ax.axvline(0,color='black',lw=.7);ax.set(yticks=range(3),yticklabels=['H1','H2','H3'],xlabel='Accuracy contrast (percentage points), simultaneous partition-t interval')
    save('primary-hypotheses','Predeclared primary Accuracy effects (Bonferroni family)',primary)
    def partitions(ax,lopo=False):
        for name,r in result['analysis']['primary'].items():
            points=r['leaveOnePartitionOut'] if lopo else r['partitionEffects']
            if points:ax.plot([str(v['omitted'] if lopo else v['partition']) for v in points],[100*v['mean' if lopo else 'effect'] for v in points],marker='o',label=name)
        ax.axhline(0,color='black',lw=.7);ax.set(xlabel='Omitted partition' if lopo else 'Partition assignment seed',ylabel='Accuracy contrast (percentage points)')
    save('partition-effects','All independent-partition primary effects',partitions)
    save('leave-one-partition-out','Sensitivity to omitting one partition',lambda ax:partitions(ax,True))
    def ranking(ax):
        groups=defaultdict(lambda:[0,0])
        for r in rows(folder,'mechanism-ranking.csv'):
            if r['kind']=='width' and r['channel']=='both':
                v=groups[(r['cohort'],r['policy'],r['scenario'])];v[0]+=1;v[1]+=int(float(r['changedSelected'])>0)
        for cohort,policy in sorted({k[:2] for k in groups}):
            if all((cohort,policy,u) in groups for u in ('U0','U1','U2')):
                ax.plot(range(3),[groups[(cohort,policy,u)][1]/groups[(cohort,policy,u)][0] for u in ('U0','U1','U2')],marker='o',label=cohort+'/'+policy)
        ax.set(xticks=range(3),xticklabels=['U0','U1','U2'],ylabel='Fraction of saved states changing top-K versus A1')
    save('ranking-change-noise','Observed width-to-selection mechanism',ranking)
    def residuals(ax):
        groups=defaultdict(list)
        for r in rows(folder,'observation-calibration.csv'):groups[(r['policy'],round(float(r['timeWidth']),2))].append(float(r['timeRelativeError']))
        for policy in result['protocol']['policies']:
            pp=sorted((x,statistics.mean(v)) for (p,x),v in groups.items() if p==policy)
            if pp:ax.plot([x for x,y in pp],[y for x,y in pp],marker='.',label=policy)
        ax.set(xlabel='Time width (binned)',ylabel='Mean selected-only relative duration residual')
    save('width-residual-diagnostics','TFN width and observed residual (not confidence coverage)',residuals)
    def scatter(ax,x,label):
        for policy in result['protocol']['policies']:
            pp=[r for r in result['runs'] if r['policy']==policy and r.get(x) is not None]
            if pp:ax.scatter([r[x] for r in pp],[r['accuracy'] for r in pp],label=policy,s=15,alpha=.65)
        ax.set(xlabel=label,ylabel='Final test accuracy')
    save('class-diversity-accuracy','Exploratory selection/learning association (not mediation)',lambda ax:scatter(ax,'meanSelectedClassEntropy','Mean selected training-class entropy'))
    save('fairness-accuracy','Fairness and final accuracy',lambda ax:scatter(ax,'opportunityGini','Opportunity-adjusted selection Gini'))


if __name__=='__main__':
    import argparse,json
    parser=argparse.ArgumentParser();parser.add_argument('folder',type=Path);arg=parser.parse_args()
    generate_plots(arg.folder,json.loads((arg.folder/'final-robustness-results.json').read_text()))
