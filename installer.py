#!/usr/bin/env python3
"""Restore pinned V4 from local, authorized backup parts. No network or package installs."""
import argparse, contextlib, fcntl, hashlib, json, os, platform, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
MANIFEST = HERE / 'manifest.json'
APP = 'openframe-production-pro-v3'
TOOLS = 'remotion-system-tools-v4'
ORDER = ('system-tools', 'core', 'python', 'voice-model', 'whisper-small')
DEFAULT = Path.home() / '.remotion-v4'
CHUNK = 1024 * 1024
def log(s): print(s, flush=True)
def need(cond, msg):
    if not cond: raise RuntimeError(msg)
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for data in iter(lambda:f.read(CHUNK),b''): h.update(data)
    return h.hexdigest()
def read(p): return json.loads(p.read_text())
def write(p,o):
    t=p.with_suffix('.tmp')
    t.write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
    os.replace(t,p)
def run(args, cwd=None, env=None):
    subprocess.run([str(x) for x in args], cwd=cwd, env=env, check=True)
def host():
    need(sys.version_info >= (3,8),'Host Python 3.8+ required')
    need(platform.system()=='Linux' and platform.machine()=='x86_64','Linux x86_64 required')
    for c in ('bash','tar','getconf','realpath','uname','sha256sum','unshare'):
        need(shutil.which(c),f'Host command missing: {c}')
    glibc=subprocess.check_output(['getconf','GNU_LIBC_VERSION'],text=True).strip()
    m=re.fullmatch(r'glibc (\d+)\.(\d+)(?:\.\d+)?',glibc)
    need(m and tuple(map(int,m.groups())) >= (2,41),f'{glibc}: exact V4 portable tools require glibc >= 2.41; use a compatible environment; no OS upgrades attempted')
    log(f'Host: {platform.machine()} / {glibc} / {os.cpu_count()} logical CPUs')
    # Fail fast when platform forbids the namespace; never bypass isolation.
    run(['unshare','--user','--map-root-user','--net','true'])
def verify(parts, manifest):
    missing=[p['filename'] for g in ORDER for p in manifest[g]['parts'] if not (parts/p['filename']).is_file()]
    need(not missing,'Missing backup files (materialize through authorized Library or copy locally):\n'+'\n'.join(missing))
    for g in ORDER:
        total=hashlib.sha256(); size=0
        for p in manifest[g]['parts']:
            f=parts/p['filename']; need(f.stat().st_size==p['size_bytes'],f'Wrong size: {f.name}')
            h=hashlib.sha256()
            with f.open('rb') as r:
                for data in iter(lambda:r.read(CHUNK),b''):
                    h.update(data);total.update(data);size+=len(data)
            need(h.hexdigest()==p['sha256'],f'SHA-256 mismatch: {f.name}')
            log('Verified '+f.name)
        need(total.hexdigest()==manifest[g]['sha256'] and size==manifest[g]['size_bytes'],f'Combined archive mismatch: {g}')
def extract(parts, group, stage):
    # Exact trusted archive was verified above. GNU tar rejects traversal and
    # strips absolute prefixes; extract as ordinary user into a new directory.
    p=subprocess.Popen(['tar','-xzf','-','--no-same-owner','-C',str(stage)],stdin=subprocess.PIPE)
    try:
        for entry in group['parts']:
            with (parts/entry['filename']).open('rb') as f:
                shutil.copyfileobj(f,p.stdin,CHUNK)
        p.stdin.close()
        need(p.wait()==0,'tar extraction failed')
    except BaseException:
        if p.poll() is None: p.kill()
        p.wait()
        raise
def appenv(root):
    env=os.environ.copy()
    env.pop('PYTHONHOME',None);env.pop('PYTHONPATH',None);env.pop('LD_LIBRARY_PATH',None)
    env['PATH']=str(root/TOOLS/'bin')+os.pathsep+env.get('PATH','')
    env['REMOTION_SYSTEM_TOOLS']=str(root/TOOLS)
    env.update({'HF_HUB_OFFLINE':'1','TRANSFORMERS_OFFLINE':'1','HF_HUB_DISABLE_TELEMETRY':'1','DO_NOT_TRACK':'1','DISABLE_TELEMETRY':'1','CUDA_VISIBLE_DEVICES':'','PYTHONNOUSERSITE':'1'})
    return env
def doctor(root):
    env=appenv(root)
    run([root/TOOLS/'check-tools.sh'],env=env)
    run([root/APP/'preflight.sh'],cwd=root/APP,env=env)
def render(root,story,out,cache):
    need(story.is_file(),f'No story: {story}')
    need(not out.exists(),f'Output already exists; choose new directory: {out}')
    out.mkdir(parents=True)
    log(f'Render {story.name} → {out} (full log: run.log)')
    with (out/'run.log').open('w') as f:
        proc=subprocess.run([str(x) for x in [root/APP/'run-production.sh',story,'--out',out,'--cache',cache,'--no-progress']],cwd=root/APP,env=appenv(root),stdout=f,stderr=subprocess.STDOUT)
    if proc.returncode:
        # Do not copy megabytes of diagnostics into the AI context.
        with (out/'run.log').open('rb') as f:
            f.seek(max(0,(out/'run.log').stat().st_size-4096))
            log(f.read().decode('utf-8','replace'))
        raise RuntimeError(f'Render failed (exit {proc.returncode}); see {out}/run.log')
    report=read(out/'report.json')
    log(json.dumps({'output':str(out/'production.mp4'),'seconds':report.get('render_and_prepare_seconds'),'frames':report.get('total_frames'),'speech_hits':report.get('cache_hits'),'asr_hits':report.get('asr_cache_hits'),'scene_hits':report.get('scene_cache',{}).get('hits')},ensure_ascii=False))
def verify_report(out,frames,scene_count):
    r=read(out/'report.json');v=r['video'];i=r['isolation']
    need(r['voice']=='Hải Đăng' and r['total_frames']==frames and r['duration_seconds']==frames/30,'Voice or duration mismatch')
    need(v['width']==1920 and v['height']==1080 and v['frames']==frames and v['av_duration_delta']<=.075,'Media mismatch')
    need(i['interfaces']==['lo'] and i['ipv4_external_routes']==0 and i['ipv6_non_loopback_routes']==0 and i['loopback_test']=='passed' and i.get('speech_guard')=='kernel seccomp in worker','Offline proof failed')
    need(r['scene_cache']['sceneCount']==scene_count,'Scene count mismatch')
    words=[w for c in read(out/'render-plan.json')['captions'] for w in c['words']]
    need(len(words)>0 and all(0<=w['startFrame']<w['endFrame']<=frames for w in words),'Word timings invalid')
    need(all(x['endFrame']<=y['startFrame'] for x,y in zip(words,words[1:])),'Word timings overlap')
    if frames==900: need(len(words)==125,'Expected 125 words in V4 demo')
    return r,len(words)
def selftest(root,state,mode):
    testdir=Path(tempfile.mkdtemp(prefix='test-',dir=str(state)))
    story=root/APP/'tests/offline-30s.json'
    if mode=='quick':
        # Separate novel 5-second test uses the actual engine, not a cache seed.
        story=testdir/'story.json'
        shutil.copy2(HERE/'smoke-story.json',story)
        frames,n=150,1
    else: frames,n=900,6
    cache=testdir/'audio-cache'
    cold,warm=testdir/'cold',testdir/'warm'
    render(root,story,cold,cache); render(root,story,warm,cache)
    a,words=verify_report(cold,frames,n);b,_=verify_report(warm,frames,n)
    need(a['cache_hits']==0 and a['asr_cache_hits']==0,'Cold speech test not cold')
    # Scene caches may survive a previous test; report rather than mislabel.
    result_cold_scene = a['scene_cache']['renderedFrames']==frames
    need(b['cache_hits']==n and b['asr_cache_hits']==n and b['scene_cache']['hits']==n and b['scene_cache']['renderedFrames']==0,'Warm cache checks failed')
    if mode=='full': need(b['scene_cache']['blenderAsset']['hit'],'Blender cache miss')
    need(sha(cold/'production.mp4')==sha(warm/'production.mp4'),'Cold/warm MP4 hashes differ')
    result={'mode':mode,'frames':frames,'words':words,'scene_hits':n,'cold_seconds':a['render_and_prepare_seconds'],'warm_seconds':b['render_and_prepare_seconds'],'cold_scene':result_cold_scene,'cold_rendered_frames':a['scene_cache']['renderedFrames'],'warm_rendered_frames':0,'mp4_sha256':sha(warm/'production.mp4'),'directory':str(testdir),'offline':True}
    write(state/'last-test.json',result);log(json.dumps(result,ensure_ascii=False))
    return result
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,default=Path(os.environ.get('REMOTION_V4_HOME',str(DEFAULT))))
    sub=parser.add_subparsers(dest='command')
    i=sub.add_parser('install');i.add_argument('--parts',type=Path,default=Path(os.environ.get('REMOTION_V4_PARTS',str(HERE/'parts'))));i.add_argument('--test',choices=['full','quick'],default='full')
    sub.add_parser('doctor')
    t=sub.add_parser('test');t.add_argument('--mode',choices=['full','quick'],default='full')
    r=sub.add_parser('render');r.add_argument('story',type=Path);r.add_argument('--out',type=Path,required=True)
    b=sub.add_parser('batch');b.add_argument('stories',type=Path);b.add_argument('--out',type=Path,required=True)
    sub.add_parser('verify').add_argument('--parts',type=Path,default=HERE/'parts')
    args=parser.parse_args()
    if args.command=='verify': verify(args.parts.resolve(),read(MANIFEST));return
    if not args.command: parser.error('Use install, doctor, test, render or batch.')
    state=args.root.expanduser().resolve();state.mkdir(parents=True,exist_ok=True)
    root=state/'installed'; marker=state/'installed.json';ready=state/'ready.json'
    with (state/'.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        identity=sha(MANIFEST)
        if args.command=='install':
            if root.exists():
                need(marker.is_file() and read(marker)['manifest_sha256']==identity,'Existing install is incomplete or different. Preserve it and select a new --root.')
            else:
                host()
                parts=args.parts.expanduser().resolve();manifest=read(MANIFEST)
                verify(parts,manifest)
                need(shutil.disk_usage(state).free>=5*1024**3,'At least 5 GiB free after staging backup parts required; 12 GB free recommended before starting.')
                stage=Path(tempfile.mkdtemp(prefix='.extract-',dir=str(state)))
                try:
                    for g in ORDER: log('Extract '+g);extract(parts,manifest[g],stage)
                    doctor(stage)
                    stage.rename(root)
                    write(marker,{'manifest_sha256':identity,'installed_at':time.time()})
                finally:
                    if stage.exists(): shutil.rmtree(stage)
            doctor(root)
            if ready.is_file() and read(ready).get('manifest_sha256')==identity and (args.test=='quick' or read(ready).get('mode')=='full'):
                log('READY: existing verified install, no extraction or video retest');return
            result=selftest(root,state,args.test)
            write(ready,{'manifest_sha256':identity,**result})
            log('READY')
        else:
            need(marker.is_file() and read(marker)['manifest_sha256']==identity,'Install first')
            if args.command=='doctor': doctor(root);return
            if args.command=='test':
                doctor(root);result=selftest(root,state,args.mode);write(ready,{'manifest_sha256':identity,**result});return
            need(ready.is_file() and read(ready)['manifest_sha256']==identity,'Complete installation test first')
            cache=state/'audio-cache'
            if args.command=='render': render(root,args.story.resolve(),args.out.resolve(),cache)
            elif args.command=='batch':
                stories=sorted(args.stories.resolve().glob('*.json'));need(stories,'No JSON stories found')
                dest=args.out.resolve();need(not dest.exists(),'Batch output must be a new directory');dest.mkdir(parents=True)
                errors=[]
                for story in stories:
                    try: render(root,story,dest/story.stem,cache)
                    except (RuntimeError,subprocess.CalledProcessError,OSError,ValueError,KeyError) as e: errors.append({'story':story.name,'error':str(e)});log(f'FAILED {story.name}: {e}')
                write(dest/'batch-report.json',{'jobs':len(stories),'failed':errors})
                need(not errors,'One or more jobs failed; see batch-report.json')
if __name__=='__main__':
    try: main()
    except (RuntimeError, OSError, subprocess.CalledProcessError, ValueError, KeyError) as e:
        print('ERROR:',e,file=sys.stderr);sys.exit(1)
