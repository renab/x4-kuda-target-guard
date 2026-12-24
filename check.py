"""Report matched-window diagnostics and preserve evidence after the observation."""
import re,json,sys,hashlib
from pathlib import Path
profile=Path(sys.argv[1])
mode=sys.argv[2]
assert mode in ('Control','Integrated') and profile.name=='871011'
base=Path('tests/kaelith')
path=profile/f'Guard-{mode}.log'
snapshot=path.read_bytes()
raw=snapshot.decode('utf8',errors='replace')
stack=dict(re.findall(r'PrintExtensionList: +id: (.+?) +name: .*?version: +(\S+)',raw))
expect=json.loads((base/'off094/stack.json').read_text())
expect['renab_kuda_target_guard']='0.01'
if mode=='Integrated':
    del expect['kaelith_privateers']
    expect['josh_fleet_doctrine']='1.47'
assert stack==expect, (stack.keys()^expect.keys(),{k:v for k,v in stack.items() if v!=expect.get(k)})
assert hashlib.sha256((profile/'save/save_001.xml.gz').read_bytes()).hexdigest().upper()==json.loads((base/'source.json').read_text())[r'save\save_001.xml.gz']
seen=re.search(r'^\[Scripts\] ([\d.]+) .*?aicontext<order.fight.attack.object,(\w+)>: SED-551 \(Mandalorian Death Watch\).*$',raw,re.M)
assert seen,'Waiting for NPC'
start=float(seen[1])
assert abs(start-253123.69)<.05
end=max(map(float,re.findall(r'^\[\w+\s*\] ([\d.]+) ',raw,re.M)))
errors=[line for line in raw.splitlines() if line.startswith('[=ERROR=]') and re.search(r'kAAIT_result_attackTarget|renab_kuda_target_guard|kuertee_aait_interrupts|on entity '+seen[2]+r':|JFD|groups\.lua',line,re.I)]
times=[float(line.split()[1]) for line in errors if '$kAAIT_result_attackTarget.defensible' in line]
npc=[line for line in raw.splitlines() if '>: SED-551 ' in line]
profiles=[line for line in npc if 'kAAIT_result_orderProfileId' in line]
data=dict(mode=mode,extensions=len(stack),elapsed=round(end-start,2),first10=sum(start<=t<start+10 for t in times),total=len(times),errors=len(errors),npc_lines=len(npc),profile_reads=len(profiles))
print(data)
if '--archive' in sys.argv:
    assert end-start>=30 and npc and profiles
    out=Path('kuda')/sys.argv[sys.argv.index('--archive')+1]
    out.mkdir()
    for key,obj in [('summary',data),('stack',stack)]:
        (out/(key+'.json')).write_text(json.dumps(obj,indent=2),encoding='utf8')
    for key,lines in [('errors',errors),('npc',npc)]:
        (out/(key+'.log')).write_text('\n'.join(lines),encoding='utf8')
    (out/'hash.txt').write_text(hashlib.sha256(snapshot).hexdigest())
    assert not errors,errors[:1]

