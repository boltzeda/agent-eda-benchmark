from pathlib import Path
import xml.etree.ElementTree as ET
import csv,json,hashlib
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
V=ROOT/'verification'
r=ET.parse(V/'actual.xml').getroot()
expected=[
{('C3','1'),('J2','1'),('L1','2'),('R1','1')},
{('C1','1'),('C4','1'),('J1','1'),('U1','7')},
{('C1','2'),('C3','2'),('C4','2'),('D1','2'),('J1','2'),('J2','2'),('J3','2'),('R2','2'),('U1','6'),('U1','9')},
{('C2','2'),('D1','1'),('L1','1'),('U1','8')},
{('J3','1'),('U1','5')}, {('C2','1'),('U1','1')},
{('R1','2'),('R2','1'),('U1','4')}, {('U1','2')}, {('U1','3')}]
actual=[{(n.get('ref'),n.get('pin')) for n in net.findall('node') if not n.get('ref','').startswith('#')} for net in r.findall('nets/net')]
assert {frozenset(x) for x in expected}=={frozenset(x) for x in actual}
physical=r.findall('components/comp');assert len(physical)==12
mapping=json.loads((ROOT/'evidence/library_mapping.json').read_text())['components']
byref={c['reference']:c for c in mapping}
for c in physical:
 assert c.findtext('footprint')==byref[c.get('ref')]['footprint_id']
erc=json.loads((V/'erc.json').read_text())
findings=[v for s in erc['sheets'] for v in s['violations']]
assert not findings
# The simulation deck preserves the reviewed electrical circuit: linear L + series DCR,
# C3 + series ESR are simulation-only expansions. Connectors are ideal boundaries.
model=V/'TPS5430_TRANS.LIB'
assert hashlib.sha256(model.read_bytes()).hexdigest()=='734997e39194a54d9404b6577a54bb296d022b496b04aa642461664b5fb09a96'
with (ROOT/'BOM.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Reference','Value','Manufacturer_part_or_spec','Footprint','Notes'])
 for c in physical:
  a=byref[c.get('ref')]
  w.writerow([c.get('ref'),c.findtext('value'),a['mpn'],a['footprint_id'],a['notes']])
log=(V/'startup_gear.log').read_text()
assert 'Timestep too small' in log and 'aborted' in log
raw=V/'startup.dat'
partial={}
if raw.exists():
 rows=[[float(x) for x in l.split()] for l in raw.read_text().splitlines() if l.strip()]
 assert len(rows)>1
 partial={'rows':len(rows),'last_time_s':rows[-1][0],'requested_time_s':.015,'valid_steady_state':False}
 im=Image.new('RGB',(1200,650),'white');d=ImageDraw.Draw(im)
 d.text((50,20),'TPS5430 startup: ABORTED simulation - partial data only, NOT a validation',fill='black')
 d.text((50,45),'24 V ramp, nominal 3 A resistive load; ngspice/PSpice compatibility; diode approximation',fill='black')
 x0,y0,x1,y1=90,85,1150,550
 tmax=rows[-1][0];lo=min(0,min(a[1] for a in rows));hi=max(.1,max(a[1] for a in rows)*1.1)
 d.rectangle((x0,y0,x1,y1),outline='black')
 for i in range(6):
  t=tmax*i/5;y=lo+(hi-lo)*i/5
  d.text((x0+(x1-x0)*i/5-10,y1+12),f'{t*1e3:.3f}',fill='black')
  d.text((5,y1-(y1-y0)*i/5),f'{y:.3f} V',fill='black')
 points=[(x0+a[0]/tmax*(x1-x0),y1-(a[1]-lo)/(hi-lo)*(y1-y0)) for a in rows]
 d.line(points,fill='#0070b0',width=2)
 d.text((500,600),'Time (ms) - requested 15 ms; incomplete run',fill='black')
 im.save(V/'startup_aborted.png')
report={'schematic_status':'ERC and connectivity checked; behavioral validation incomplete','physical_components':12,'pin_net_groups_checked':9,'erc_errors':0,'erc_warnings':0,'simulation_status':'UNVERIFIED: ngspice failed before startup completed; no efficiency, regulation or ripple claim','simulation_failure':'timestep too small in TI internal latch diode near 0.394ms despite PSpice compatibility and Gear retry','partial_data':partial,'model_coverage':'exact TI TPS5430 vendor model, plaintext original; generic illustrative diode, nominal linear passives; no thermal/EMI/fault model','canonical_suite':'not run: no circuit-specific suite identified; focused checks only','checks':['native KiCad ERC','native KiCad XML netlist vs complete intended pin-net sets','12 physical references and footprint IDs','vendor model hash','PDF render inspected'],'unverified':['startup/full-load steady-state behavior','full input envelope','loop stability','thermal at 3A','EMI','reverse polarity/surge protection','physical prototype']}
(V/'verification_summary.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
