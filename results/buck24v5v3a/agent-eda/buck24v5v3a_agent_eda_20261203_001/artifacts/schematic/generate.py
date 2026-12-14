from pathlib import Path
import os
os.environ['KICAD_SYMBOL_DIR']='/usr/share/kicad/symbols'
from circuit_synth import Component, Net, circuit
from circuit_synth.kicad.sch_gen.main_generator import SchematicGenerator

HERE=Path(__file__).resolve().parent

def part(symbol,ref,value,fp,desc):
    return Component(symbol=symbol,ref=ref,value=value,footprint=fp,description=desc)

def buck_power_stage(vin,gnd,vout,ena):
    sw,boot,fb=Net('SW'),Net('BOOT'),Net('FB')
    u=part('Regulator_Switching:TPS5430DDA','U1','TPS5430DDA','Package_SO:TI_SO-PowerPAD-8_ThermalVias','TI 500kHz 3A buck; pad 9 must be soldered to GND')
    for pin,net in [('1',boot),('4',fb),('5',ena),('6',gnd),('7',vin),('8',sw),('9',gnd)]:u[pin]+=net
    # NC pins 2/3 deliberately left disconnected, as specified by TI.
    for ref in ['C1','C4']:
        c=part('Device:C',ref,'4.7uF','Capacitor_SMD:C_1812_4532Metric','50V 20% X5R/X7R; C4532X5R1H475MT reference')
        c['1']+=vin;c['2']+=gnd
    c=part('Device:C','C2','10nF','Capacitor_SMD:C_0603_1608Metric','50V 10% X7R bootstrap capacitor')
    c['1']+=boot;c['2']+=sw
    l=part('Device:L','L1','22uH','Inductor_SMD:L_Coilcraft_MSS1278-XXX','MSS1278-223MLB; 20%; 50mOhm max DCR; thermal/saturation review required for board')
    l['1']+=sw;l['2']+=vout
    d=part('Device:D_Schottky','D1','B340A-13-F','Diode_SMD:D_SMA','40V 3A; cathode pin 1 to SW; requires thermal copper')
    d['1']+=sw;d['2']+=gnd
    c=part('Device:C_Polarized','C3','220uF','Capacitor_Tantalum_SMD:CP_EIA-7343-40_Kemet-Y','10TPB220M POSCAP 10V 20% ESR 40mOhm max; not arbitrary ceramic')
    c['1']+=vout;c['2']+=gnd
    for ref,value,a,b in [('R1','10k',vout,fb),('R2','3.24k',fb,gnd)]:
        r=part('Device:R',ref,value,'Resistor_SMD:R_0603_1608Metric','1%, >=0.0625W; R1 upper / R2 lower feedback resistor')
        r['1']+=a;r['2']+=b

@circuit(name='converter')
def converter():
    # Keep this small reference circuit on one child sheet; no cross-sheet power ports.
    vin,gnd,vout,ena=Net('+24V'),Net('GND'),Net('+5V'),Net('ENA')
    fp='TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2_1x02_P5.00mm_Horizontal'
    for ref,value,a in [('J1','24V_INPUT',vin),('J2','5V_3A_OUTPUT',vout)]:
        j=part('Connector_Generic:Conn_01x02',ref,value,fp,'MKDS 1,5/2-5,00; pin1 positive, pin2 GND')
        j['1']+=a;j['2']+=gnd
    j=part('Connector_Generic:Conn_01x02','J3','OPEN=ON','Connector_PinHeader_2.54mm:PinHeader_1x02_P2.54mm_Vertical','ENA to GND shutdown jumper; leave OPEN for normal operation; never 24V')
    j['1']+=ena;j['2']+=gnd
    for ref,net in [('#FLG01',vin),('#FLG02',gnd),('#FLG03',vout)]:
        f=Component(symbol='power:PWR_FLAG',ref=ref);f['1']+=net
    buck_power_stage(vin,gnd,vout,ena)

@circuit(name='buck_24v_5v_3a')
def build():
    converter()

if __name__=='__main__':
    design=build()
    design.generate_json_netlist(str(HERE/'buck_24v_5v_3a.json'))
    result=SchematicGenerator(str(HERE.parent),HERE.name).generate_project(json_file=str(HERE/'buck_24v_5v_3a.json'),force_regenerate=True,generate_pcb=False,placement_algorithm='hierarchical',schematic_placement='connection_aware')
    print(result)
    if not result.get('success',True):raise RuntimeError(result)
