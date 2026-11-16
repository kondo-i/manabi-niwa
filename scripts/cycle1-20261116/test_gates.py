#!/usr/bin/env python3
"""Adversarial gate regressions; synthetic fixtures stay in a new temp directory."""
import copy,csv,hashlib,json,pathlib,shutil,subprocess,sys,tempfile
repo=pathlib.Path(__file__).resolve().parents[2]
import argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--data-dir',type=pathlib.Path,default=repo/'data/cycle1-20261116/final')
args=parser.parse_args()
sys.path.insert(0,str(repo/'scripts/cycle1-20261116'))
from prepare import MISSING,dump_csv,write_json
from verify import exact_json,read_csv
root=pathlib.Path(tempfile.mkdtemp(prefix='cycle1-gate-recheck-'))
base=root/'base'; shutil.copytree(args.data_dir,base)
qs=json.loads((base/'questions.json').read_text())
def digest(q):
    view={'id':q['id'],'prompt':q['prompt'],'choices':sorted(q['choices'])}
    return hashlib.sha256(json.dumps(view,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()).hexdigest()
for q in qs:
    rec={'id':q['id'],'chosen_answer':q['correct_answer'],'rationale':'SYNTHETIC gate regression fixture, not a real blind solve.','input_sha256':digest(q),'other_correct_options':[],'missing_conditions':[]}
    q['self_audit']['a']={'solved_answer':q['correct_answer'],'matches_registered':True,'blind_record':rec}
def sync(path,questions):
    write_json(path/'questions.json',questions); dump_csv(path/'questions.csv',questions)
    changes=[{'id':q['id'],'field':k,'before':MISSING,'after':v,'reason':'SYNTHETIC gate regression fixture'}for q in questions for k,v in q.items()]
    write_json(path/'changes.json',changes); dump_csv(path/'changes.csv',changes)
def run(path,more=[]):
    cmd=[sys.executable,'-B',str(repo/'scripts/cycle1-20261116/verify.py'),'--data-dir',str(path)]+more
    r=subprocess.run(cmd,cwd=repo,text=True,capture_output=True)
    try:
        result=json.loads(r.stdout)
        return {'exit':r.returncode,'machine_gate':result['machine_gate'],'failures':result['failures'],'report':result['output_dir']}
    except json.JSONDecodeError:return {'exit':r.returncode,'stderr':r.stderr[-900:]}
def variant(name,edit):
    path=root/name;shutil.copytree(base,path)
    questions=json.loads((path/'questions.json').read_text());edit(questions);sync(path,questions)
    return path
sync(base,qs)
results={'root':str(root),'fixture_warning':'ALL blind records are synthetic. Baseline PASS confirms only gate fixture consistency, not real content or a real solve.','verify_sha256':hashlib.sha256((repo/'scripts/cycle1-20261116/verify.py').read_bytes()).hexdigest(),'baseline_synthetic_fixture':run(base)}
for key,mutator in [('empty_record',lambda q:q[0]['self_audit']['a'].update(blind_record={})),('blank_rationale',lambda q:q[0]['self_audit']['a']['blind_record'].update(rationale='   ')),('number_rationale',lambda q:q[0]['self_audit']['a']['blind_record'].update(rationale=1)),('wrong_digest',lambda q:q[0]['self_audit']['a']['blind_record'].update(input_sha256='0'*64)),('empty_explanation',lambda q:q[0].update(explanation='')),('numeric_matches_flag',lambda q:q[0]['self_audit']['a'].update(matches_registered=1))]:
    results[key]=run(variant(key,mutator))
path=root/'csv_bool_as_number';shutil.copytree(base,path)
with (path/'questions.csv').open(newline='')as s:r=csv.DictReader(s);fields=r.fieldnames;rows=list(r)
x=json.loads(rows[0]['self_audit']);x['a']['matches_registered']=1;rows[0]['self_audit']=json.dumps(x,ensure_ascii=False)
with(path/'questions.csv').open('w',newline='')as s:w=csv.DictWriter(s,fieldnames=fields);w.writeheader();w.writerows(rows)
results['csv_bool_as_number']=run(path)
path=root/'before_bool_as_number';shutil.copytree(base,path)
changes=json.loads((path/'changes.json').read_text());changes[0]['before']={'$field_absent':1};write_json(path/'changes.json',changes);dump_csv(path/'changes.csv',changes)
results['before_bool_as_number']=run(path)
empty_logs=root/'no_logs';empty_logs.mkdir();results['missing_author_logs']=run(base,['--author-changes-dir',str(empty_logs)])
wrong_logs=root/'wrong_named_logs';wrong_logs.mkdir()
for p in (repo/'data/cycle1-20261116').glob('author_changes_*.json'):
    name=p.name if p.name!='author_changes_english.json' else 'author_changes_extra.json'
    shutil.copy(p,wrong_logs/name)
results['wrong_named_author_log']=run(base,['--author-changes-dir',str(wrong_logs)])
results['direct_exact_json']={'nested_bool_int_distinct':not exact_json({'v':[True]},{'v':[1]}),'null_absent_distinct':not exact_json({'v':None},{}),'empty_null_distinct':not exact_json({'v':''},{'v':None})}
results['csv_negative_cases']={}
for name,rows in {'duplicate_header':[['id','id'],['"discarded"','"correct"']],'empty_header':[['id',''],['"correct"','null']],'short_row':[['id','v'],['"correct"']],'long_row':[['id'],['"correct"','null']]}.items():
    p=root/(name+'.csv')
    with p.open('w',newline='')as s:csv.writer(s).writerows(rows)
    try:read_csv(p);result={'rejected':False}
    except (ValueError,TypeError)as e:result={'rejected':True,'error':str(e)}
    results['csv_negative_cases'][name]=result
(root/'summary.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(results,ensure_ascii=False,indent=2))

negative_keys=['empty_record','blank_rationale','number_rationale','wrong_digest','empty_explanation','numeric_matches_flag','csv_bool_as_number','before_bool_as_number','missing_author_logs','wrong_named_author_log']
assert results['baseline_synthetic_fixture']['exit']==0, 'Synthetic control failed'
assert all(results[k]['exit']==1 for k in negative_keys), 'An invalid fixture passed'
assert all(v['rejected'] for v in results['csv_negative_cases'].values()), 'Malformed CSV accepted'
assert all(results['direct_exact_json'].values()), 'JSON value types conflated'
print('14 negative cases rejected; 3 strict-value comparisons and synthetic control verified. Not content approval.')
