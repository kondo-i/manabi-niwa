"""Read published assets and compare them to the promoted, committed source."""
from pathlib import Path
import argparse
import concurrent.futures
import hashlib
import json
import subprocess


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--local',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--version',type=int,required=True)
    p.add_argument('--site-source-sha',required=True)
    p.add_argument('--url',default='https://kondo-study-lab.vast-stone-7426.chatgpt.site')
    p.add_argument('--corrections',type=Path)
    args=p.parse_args()
    local=args.local.resolve();out=args.output.resolve();out.mkdir(parents=True,exist_ok=True)
    release=json.loads((local/'release.json').read_text())
    catalog=json.loads((local/'data/catalog.json').read_text())
    patched={q['id'] for q in json.loads(args.corrections.read_text())} if args.corrections else set()
    files={'index.html','release.json','data/catalog.json','app.js','content.js'}
    for unit in catalog['units']:
        for pack in unit['packs']:
            qs=json.loads((local/pack['file']).read_text())
            if unit['id'].startswith('expand-') or any(q['id'] in patched for q in qs):
                files.add(pack['file'])
                files.update(q['figure']['src'] for q in qs if q.get('figure'))
    def check(f):
        dest=out/f;dest.parent.mkdir(parents=True,exist_ok=True)
        subprocess.run(['curl','-fsSL','--compressed','--max-time','30',args.url+'/'+f,'-o',str(dest)],check=True)
        expected=hashlib.sha256((local/f).read_bytes()).hexdigest()
        actual=hashlib.sha256(dest.read_bytes()).hexdigest()
        assert expected==actual,f
        return {'file':f,'sha256':actual,'matches_promoted_source':True}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results=list(pool.map(check,sorted(files)))
    actual=json.loads((out/'data/catalog.json').read_text())
    assert len(actual['units'])==release['regular_units']
    assert len(actual['examSections'])==release['exam_sections']
    assert json.loads((out/'release.json').read_text())==release
    report={'url':args.url,'status':'verified by native publication and HTTP reads',
            'version_number':args.version,'site_source_sha':args.site_source_sha,
            'curriculum_source_sha':release['curriculum_source_sha'],
            'regular_units':release['regular_units'],'exam_sections':release['exam_sections'],
            'question_ids':release['unique_questions'],'files_verified':results,
            'browser_qa':False,'iphone_qa':False}
    (out/'live_verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='files_verified'},ensure_ascii=False))

if __name__=='__main__':main()
