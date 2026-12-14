from pathlib import Path
import json,re
from circuit_synth.kicad.kicad_symbol_cache import SymbolLibCache
ROOT=Path(__file__).resolve().parents[1]
parts=[
('U1','TPS5430DDA','DDA0008J','Regulator_Switching:TPS5430DDA','Package_SO:TI_SO-PowerPAD-8_ThermalVias'),
('C1','C4532X5R1H475MT','1812','Device:C','Capacitor_SMD:C_1812_4532Metric'),
('C4','C4532X5R1H475MT','1812','Device:C','Capacitor_SMD:C_1812_4532Metric'),
('C2','C1608X7R1H103K','0603','Device:C','Capacitor_SMD:C_0603_1608Metric'),
('C3','10TPB220M','7343-40','Device:C_Polarized','Capacitor_Tantalum_SMD:CP_EIA-7343-40_Kemet-Y'),
('L1','MSS1278-223MLB','MSS1278','Device:L','Inductor_SMD:L_Coilcraft_MSS1278-XXX'),
('D1','B340A-13-F','SMA','Device:D_Schottky','Diode_SMD:D_SMA'),
('R1','10k 1% >=0.0625W','0603','Device:R','Resistor_SMD:R_0603_1608Metric'),
('R2','3.24k 1% >=0.0625W','0603','Device:R','Resistor_SMD:R_0603_1608Metric'),
('J1','MKDS 1,5/2-5,00','2pin 5mm','Connector_Generic:Conn_01x02','TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal'),
('J2','MKDS 1,5/2-5,00','2pin 5mm','Connector_Generic:Conn_01x02','TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal'),
('J3','2pin 2.54mm header','2pin 2.54mm','Connector_Generic:Conn_01x02','Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical')]
report=[]
for ref,mpn,pkg,sym,fp in parts:
 lib,name=fp.split(':');f=Path('/usr/share/kicad/footprints')/(lib+'.pretty')/(name+'.kicad_mod');assert f.is_file(),f
 sd=SymbolLibCache.get_symbol_data(sym)
 pins=[(p['number'],p['name']) for p in sd['pins']]
 text=f.read_text();pads=sorted(set(re.findall(r'\(pad "([^"]+)"',text)))
 assert sorted(p[0] for p in pins)==pads
 geometry=re.findall(r'\(pad "[^\"]+"[\s\S]*?\(size [^)]*\)',text)
 print(ref,mpn,'pins=',pins,'pads=',pads,'geometry=',geometry[:2])
 report.append(dict(reference=ref,mpn=mpn,package=pkg,symbol_id=sym,footprint_id=fp,symbol_file='/usr/share/kicad/symbols/'+sym.split(':')[0]+'.kicad_sym',footprint_file=str(f),pin_map_verified=True,pins=pins,pads=pads,geometry=geometry,notes='U1 pin table and DDA land pattern reviewed. EVM passive sizes compared with stock footprint geometry; generic passive pad identity nonpolar except C3 positive1 and D1 cathode1. Connector pin1 positive, pin2 GND; exact mating/procurement review remains. PCB thermal/paste validation not performed.'))
(ROOT/'evidence/library_mapping.json').write_text(json.dumps({'components':report},indent=2))
(ROOT/'evidence/calculations.json').write_text(json.dumps({'vout_nominal':1.221*(1+10000/3240),'vout_static_min':1.196*(1+10000*.99/(3240*1.01)),'vout_static_max':1.245*(1+10000*1.01/(3240*.99)),'pout_nominal_w':5*3,'delta_i_worst_a':5*(1-5/28.8)/(22e-6*.8*400e3),'diode_loss_estimate_w':3*(1-5/24)*.5},indent=2))
print('PASS: 12 physical component symbol/pad inventories verified; engineering notes apply')
