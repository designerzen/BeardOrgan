import math
import radio
from microbit import (Image,accelerometer,button_a,button_b,display,pin0,pin1,pin2,running_time,sleep,)
try:
 from microbit import microphone as _MIC
except ImportError:
 _MIC=None
try:
 from microbit import pin_logo as _LOGO
except ImportError:
 _LOGO=None
try:
 import neopixel as _NEOPIXEL
except ImportError:
 _NEOPIXEL=None
try:
 import music as _MUSIC
except ImportError:
 _MUSIC=None
SCALES=(("MAJ",(0,2,4,5,7,9,11,12)),("MIN",(0,2,3,5,7,8,10,12)),("PMA",(0,2,4,7,9,12,14,16)),("PMI",(0,3,5,7,10,12,15,17)),("BLU",(0,3,5,6,7,10,12,15)),("DOR",(0,2,3,5,7,9,10,12)),("CHR",(0,1,2,3,4,5,6,7,8,9,10,11,12)),)
MODE_NAMES=("GAT","LEG","NOD","CHD","ARP","DRM","CC","DRN")
TRIG_NAMES=("SW","FSR","INR","AUT","MIC","OPT")
def clamp(val,lo,hi):
 if val<lo:return lo
 if val>hi:return hi
 return val
def msg_note_on(chan,note,vel):return bytes((144|(chan&0x0F),clamp(int(note),0,127),clamp(int(vel),0,127),))
def msg_note_off(chan,note,vel=0):return bytes((128|(chan&0x0F),clamp(int(note),0,127),clamp(int(vel),0,127),))
def msg_cc(chan,cc,val):return bytes((176|(chan&0x0F),clamp(int(cc),0,127),clamp(int(val),0,127),))
def msg_program(chan,prog):return bytes((-1|(chan&0x0F),clamp(int(prog),0,127),))
def msg_chan_aftertouch(chan,pressure):return bytes((208|(chan&0x0F),clamp(int(pressure),0,127),))
def msg_pitch_bend(chan,value_14bit):
 v=clamp(int(value_14bit),0,16383)
 lsb=v&0x7F
 msb=(v>>7)&0x7F
 return bytes((224|(chan&0x0F),lsb,msb))
def pack_frame(pkt_type,payload,seq=0,hat_id=0):
 if payload is None:payload=b""
 plen=len(payload)
 if plen>11:raise ValueError("Payload exceeds 11 bytes")
 hdr_id=((hat_id&0x0F)<<4)|(pkt_type&0x0F)
 seq_b=seq&0xFF
 out=bytearray(5+plen)
 out[0]=176
 out[1]=hdr_id
 out[2]=seq_b
 out[3]=plen
 chk=176^hdr_id^seq_b^plen
 for i in range(plen):
  b=payload[i]
  out[4+i]=b
  chk^=b
 out[4+plen]=chk
 return bytes(out)
def scale_note(scale_idx,step_idx,octave,root_offset=0):
 _,steps=SCALES[scale_idx%len(SCALES)]
 n_steps=len(steps)
 extra_oct=0
 idx=step_idx
 while idx<0:
  idx+=n_steps-1
  extra_oct-=1
 while idx>=n_steps:
  idx-=n_steps-1
  extra_oct+=1
 semitone=steps[idx]
 midi_note=(octave+1+extra_oct)*12+root_offset+semitone
 return clamp(midi_note,0,127)
def diatonic_chord(scale_idx,degree,octave,root_offset=0,add_seventh=False):
 _,steps=SCALES[scale_idx%len(SCALES)]
 base_len=len(steps)-1 if len(steps)>1 and steps[-1]==12 else len(steps)
 intervals=(0,2,4,6) if add_seventh else (0,2,4)
 notes=[]
 for iv in intervals:
  raw_idx=degree+iv
  oct_shift=raw_idx//base_len
  deg_in_oct=raw_idx%base_len
  midi_n=(octave+1+oct_shift)*12+root_offset+steps[deg_in_oct]
  notes.append(clamp(midi_n,0,127))
 return tuple(notes)
class HysteresisQuantizer:
 def __init__(s,lo,hi,count,hyst_ratio=0.22):
  s.lo=lo
  s.hi=hi
  s.count=count
  s.hyst_ratio=hyst_ratio
  s.current=count//2
 def configure(s,count):
  if count!=s.count:
   s.count=count
   s.current=clamp(s.current,0,count-1)
 def update(s,val):
  if s.count<=1:
   s.current=0
   return 0
  span=float(s.hi-s.lo)
  if span<=0:return s.current
  step_w=span/s.count
  hyst=step_w*s.hyst_ratio
  pos=(val-s.lo)/step_w
  idx=int(pos)
  idx=clamp(idx,0,s.count-1)
  if idx>s.current:
   boundary=s.lo+(s.current+1)*step_w+hyst
   if val>=boundary:s.current=idx
  elif idx<s.current:
   boundary=s.lo+s.current*step_w-hyst
   if val<=boundary:s.current=idx
  return s.current
def orient_axes(ax,ay,az):
 if 'front_vertical'=="crown_down":return (-ax,ay,-az)
 if 'front_vertical'=="front_vertical":return (ax,-az,-ay)
 return (ax,ay,az)
def compute_pitch_roll(rx,ry,rz):
 roll=math.degrees(math.atan2(rx,math.sqrt(ry*ry+rz*rz)+1e-6))
 pitch=math.degrees(math.atan2(-ry,math.sqrt(rx*rx+rz*rz)+1e-6))
 if False:roll=-roll
 if False:pitch=-pitch
 return (pitch,roll)
class HatInstrument:
 def __init__(s):
  s.mode=1
  s.scale_idx=3
  s.trig_mode=3
  s.channel=0
  s.muted=False
  s.zero_pitch=0.0
  s.zero_roll=0.0
  s.ambient_light=120
  s.f_pitch=0.0
  s.f_roll=0.0
  s.prev_ax=0
  s.prev_ay=0
  s.prev_az=-1024
  s.oct_q=HysteresisQuantizer(-32,32,6-2+1,0.25)
  s.note_q=HysteresisQuantizer(-40,40,len(SCALES[s.scale_idx][1]),0.22)
  s.active_notes=[]
  s.last_note=-1
  s.seq=0
  s.trig_active=False
  s.trig_pressure=0
  s.nod_release_at=0
  s.last_nod_at=0
  s.last_drum_at=0
  s.last_hb_at=0
  s.last_cc_at=0
  s.last_light_at=0
  s.cached_light=120
  s.arp_step=0
  s.arp_next_at=0
  s.drone_latched=False
  s.drone_note=-1
  s.drone_melody_note=-1
  s.np=None
  if False and _NEOPIXEL is not None:
   try:
    s.np=_NEOPIXEL.NeoPixel(pin1,3)
   except Exception:
    s.np=None
  s.last_cc_vals={}
  s.last_bend=8192
  s._a_down_at=0
  s._b_down_at=0
  s._a_long_fired=False
  s._b_long_fired=False
  s._ab_handled=False
  s._logo_was_touched=False
  s._hud_until=0
 def _next_seq(s):
  s.seq=(s.seq+1)&0xFF
  return s.seq
 def send_midi(s,payload,redundant=False):
  if not payload:return
  s=s._next_seq()
  frame=pack_frame(1,payload,seq=s,hat_id=0)
  radio.send_bytes(frame)
  if redundant:
   sleep(2)
   radio.send_bytes(frame)
 def send_panic(s):
  s.release_all_notes()
  s=s._next_seq()
  frame=pack_frame(3,bytes((s.channel,)),seq=s,hat_id=0)
  radio.send_bytes(frame)
  sleep(2)
  radio.send_bytes(frame)
 def send_heartbeat(s,now):
  if now-s.last_hb_at<600:return
  s.last_hb_at=now
  flags=(1 if s.muted else 0)|((s.trig_mode&0x07)<<1)
  payload=bytes((s.mode&0xFF,s.scale_idx&0xFF,s.channel&0x0F,flags))
  frame=pack_frame(2,payload,seq=s._next_seq(),hat_id=0)
  radio.send_bytes(frame)
 def send_cc_filtered(s,chan,cc,val):
  v=clamp(int(val),0,127)
  key=(chan,cc)
  prev=s.last_cc_vals.get(key,-99)
  if abs(v-prev)>=2 or (v in (0,127) and v!=prev):
   s.last_cc_vals[key]=v
   s.send_midi(msg_cc(chan,cc,v))
 def play_notes(s,chan,notes,velocity):
  if s.muted:return
  vel=clamp(velocity,1,127)
  for n in notes:
   s.send_midi(msg_note_on(chan,n,vel))
   if (chan,n) not in s.active_notes:s.active_notes.append((chan,n))
  if False and _MUSIC is not None and notes:
   freq=int(440.0*(2.0**((notes[-1]-69)/12.0)))
   try:
    _MUSIC.pitch(clamp(freq,40,4000),-1,wait=False)
   except Exception:
    pass
 def release_all_notes(s):
  if not s.active_notes:
   s.drone_latched=False
   s.drone_note=-1
   s.drone_melody_note=-1
   return
  for chan,n in s.active_notes:s.send_midi(msg_note_off(chan,n,0),redundant=True)
  s.active_notes=[]
  s.last_note=-1
  s.drone_latched=False
  s.drone_note=-1
  s.drone_melody_note=-1
  if False and _MUSIC is not None:
   try:
    _MUSIC.stop()
   except Exception:
    pass
  if s.last_bend!=8192:
   s.last_bend=8192
   s.send_midi(msg_pitch_bend(s.channel,8192))
 def configure_trigger_pin(s):
  if s.trig_mode==0:
   pin0.read_digital()
   pin0.set_pull(pin0.PULL_UP)
  elif s.trig_mode==1:
   pin0.read_digital()
   pin0.set_pull(pin0.NO_PULL)
   pin0.read_analog()
 def read_trigger(s,now,pitch_deg,roll_deg,dyn,jerk):
  vel_inertia=clamp(70+(dyn+jerk)//22,40,127)
  if s.trig_mode==0:
   pressed=pin0.read_digital()==0
   struck=pressed and not s.trig_active
   s.trig_active=pressed
   return (pressed,struck,clamp(96+dyn//18,60,127),100 if pressed else 0)
  if s.trig_mode==1:
   raw=pin0.read_analog()
   pressure_raw=(1023-raw) if True else raw
   was=s.trig_active
   if not was and pressure_raw>=140:s.trig_active=True
   elif was and pressure_raw<=95:s.trig_active=False
   span=max(1,1023-95)
   expr=clamp(((pressure_raw-95)*127)//span,0,127)
   vel=clamp(42+(expr*85)//127,42,127)
   return (s.trig_active,s.trig_active and not was,vel,expr)
  if s.trig_mode==2:
   struck=False
   if (jerk>=680 or dyn>=360) and (now-s.last_nod_at>=150):
    struck=True
    s.last_nod_at=now
    s.nod_release_at=now+420
   active=now<s.nod_release_at
   s.trig_active=active
   return (active,struck,vel_inertia,vel_inertia if active else 0)
  if s.trig_mode==3:
   outside=(abs(roll_deg)>=11 or abs(pitch_deg)>=11)
   struck=outside and not s.trig_active
   s.trig_active=outside
   return (outside,struck,vel_inertia,90 if outside else 0)
  if s.trig_mode==4:
   if _MIC is None:
    s.trig_active=False
    return (False,False,0,0)
   lvl=_MIC.sound_level()
   was=s.trig_active
   if not was and lvl>=55:s.trig_active=True
   elif was and lvl<=35:s.trig_active=False
   expr=clamp(((lvl-35)*127)//max(1,220-35),0,127)
   vel=clamp(45+(expr*82)//127,45,127)
   return (s.trig_active,s.trig_active and not was,vel,expr)
  if s.trig_mode==5:
   if now-s.last_light_at>=40:
    s.last_light_at=now
    s.cached_light=display.read_light_level()
   drop=s.ambient_light-s.cached_light
   was=s.trig_active
   active=drop>=35
   s.trig_active=active
   expr=clamp((drop*127)//max(1,s.ambient_light),0,127)
   return (active,active and not was,clamp(65+expr//2,50,127),expr)
  return (False,False,0,0)
 def calibrate(s,now):
  ax,ay,az=accelerometer.get_values()
  rx,ry,rz=orient_axes(ax,ay,az)
  pitch,roll=compute_pitch_roll(rx,ry,rz)
  s.zero_pitch=pitch
  s.zero_roll=roll
  s.f_pitch=0.0
  s.f_roll=0.0
  s.ambient_light=max(40,display.read_light_level())
  s.send_panic()
  s._flash_banner("CAL",now)
 def _flash_banner(s,text,now):
  display.show(text[0] if len(text)==1 else text,delay=220,wait=False)
  s._hud_until=now+max(450,len(text)*260)
 def poll_buttons(s,now):
  a=button_a.is_pressed()
  b=button_b.is_pressed()
  if a and b:
   if not s._ab_handled:
    s._ab_handled=True
    s._a_long_fired=True
    s._b_long_fired=True
    s.calibrate(now)
   return
  if not a and not b:s._ab_handled=False
  if a:
   if s._a_down_at==0:
    s._a_down_at=now
    s._a_long_fired=False
   elif not s._a_long_fired and (now-s._a_down_at)>=1100:
    s._a_long_fired=True
    s.release_all_notes()
    s.trig_mode=(s.trig_mode+1)%len(TRIG_NAMES)
    if s.trig_mode==4 and _MIC is None:s.trig_mode=(s.trig_mode+1)%len(TRIG_NAMES)
    s.configure_trigger_pin()
    s._flash_banner(TRIG_NAMES[s.trig_mode],now)
  elif s._a_down_at!=0:
   if not s._a_long_fired:
    s.release_all_notes()
    s.mode=(s.mode+1)%len(MODE_NAMES)
    s._flash_banner(MODE_NAMES[s.mode],now)
   s._a_down_at=0
   s._a_long_fired=False
  if b:
   if s._b_down_at==0:
    s._b_down_at=now
    s._b_long_fired=False
   elif not s._b_long_fired and (now-s._b_down_at)>=1100:
    s._b_long_fired=True
    s.release_all_notes()
    s.channel=(s.channel+1)%4
    s._flash_banner("C"+str(s.channel+1),now)
  elif s._b_down_at!=0:
   if not s._b_long_fired:
    s.release_all_notes()
    s.scale_idx=(s.scale_idx+1)%len(SCALES)
    s.note_q.configure(len(SCALES[s.scale_idx][1]))
    s._flash_banner(SCALES[s.scale_idx][0],now)
   s._b_down_at=0
   s._b_long_fired=False
  if _LOGO is not None:
   touched=_LOGO.is_touched()
   if touched and not s._logo_was_touched:
    s.muted=not s.muted
    if s.muted:
     s.send_panic()
     s._flash_banner("X",now)
    else:s._flash_banner("O",now)
   s._logo_was_touched=touched
 def _handle_gate_mode(s,now,active,struck,note,vel,pressure,roll_deg):
  if active:
   if not s.active_notes:
    s.play_notes(s.channel,(note,),vel)
    s.last_note=note
   elif True and note!=s.last_note:
    old_notes=list(s.active_notes)
    s.play_notes(s.channel,(note,),vel)
    for ch,old_n in old_notes:
     if old_n!=note:
      s.send_midi(msg_note_off(ch,old_n,0),redundant=True)
      if (ch,old_n) in s.active_notes:s.active_notes.remove((ch,old_n))
    s.last_note=note
   if now-s.last_cc_at>=40:
    s.last_cc_at=now
    if s.trig_mode in (1,4,5):
     s.send_cc_filtered(s.channel,11,pressure)
     s.send_midi(msg_chan_aftertouch(s.channel,pressure))
    if True and not True:
     bend=clamp(8192+int(roll_deg*80),0,16383)
     if abs(bend-s.last_bend)>=64:
      s.last_bend=bend
      s.send_midi(msg_pitch_bend(s.channel,bend))
  else:s.release_all_notes()
 def _handle_legato_mode(s,now,active,note,vel,pitch_deg,roll_deg):
  outside=(abs(roll_deg)>=11 or abs(pitch_deg)>=11)
  if active and s.trig_mode==0:
   if s.active_notes and now-s.last_cc_at>=40:
    s.last_cc_at=now
    mod=clamp(int(abs(roll_deg)*2.5),0,127)
    s.send_cc_filtered(s.channel,1,mod)
   return
  if outside:
   if not s.active_notes:
    s.play_notes(s.channel,(note,),vel)
    s.last_note=note
   elif note!=s.last_note:
    old_notes=list(s.active_notes)
    s.play_notes(s.channel,(note,),vel)
    for ch,old_n in old_notes:
     if old_n!=note:
      s.send_midi(msg_note_off(ch,old_n,0),redundant=True)
      if (ch,old_n) in s.active_notes:s.active_notes.remove((ch,old_n))
    s.last_note=note
  else:s.release_all_notes()
 def _handle_nod_mode(s,now,active,note,dyn,jerk):
  if s.trig_mode==0:
   if active or s.last_cc_vals.get((s.channel,64),0)!=0:s.send_cc_filtered(s.channel,64,127 if active else 0)
  if (jerk>=680 or dyn>=360) and (now-s.last_nod_at>=150):
   s.last_nod_at=now
   s.nod_release_at=now+420
   s.release_all_notes()
   vel=clamp(50+(dyn+jerk)//18,50,127)
   s.play_notes(s.channel,(note,),vel)
   s.last_note=note
  elif s.active_notes and now>=s.nod_release_at:s.release_all_notes()
 def _handle_chord_mode(s,active,step_idx,octave,vel,dyn,pressure):
  if active:
   has_analog_pressure=s.trig_mode in (1,4,5)
   add_7=(dyn>=320) or (has_analog_pressure and pressure>=96)
   chord=diatonic_chord(s.scale_idx,step_idx,octave,0,add_seventh=add_7)
   cur=tuple(n for _,n in s.active_notes)
   if cur!=chord:
    s.release_all_notes()
    s.play_notes(s.channel,chord,vel)
  else:s.release_all_notes()
 def _handle_arp_mode(s,now,active,step_idx,octave,vel,pitch_deg):
  running=active or (s.trig_mode==3)
  if not running:
   s.release_all_notes()
   s.arp_step=0
   return
  step_ms=clamp(int(185-pitch_deg*2),95,280)
  if now>=s.arp_next_at:
   s.arp_next_at=now+step_ms
   triad=diatonic_chord(s.scale_idx,step_idx,octave,0)
   pattern=(triad[0],triad[1],triad[2],clamp(triad[0]+12,0,127),triad[2],triad[1])
   n=pattern[s.arp_step%len(pattern)]
   s.arp_step=(s.arp_step+1)%len(pattern)
   s.release_all_notes()
   s.play_notes(s.channel,(n,),vel)
 def _handle_drum_mode(s,now,active,struck,pitch_deg,roll_deg,dyn,jerk,dx,dy):
  if s.active_notes and now>=s.nod_release_at:s.release_all_notes()
  if struck and s.trig_mode in (0,1):
   s.play_notes(9,(36,),118)
   s.nod_release_at=now+90
   return
  if (jerk>=680 or dyn>=360) and (now-s.last_drum_at>=125):
   s.last_drum_at=now
   vel=clamp(55+(dyn+jerk)//16,55,127)
   if roll_deg<=-18:drum=38
   elif roll_deg>=18:drum=46 if active else 42
   elif pitch_deg>=16:drum=49
   elif abs(dx)>abs(dy)*2 and abs(dx)>500:drum=47 if dx>0 else 45
   else:drum=36
   s.play_notes(9,(drum,),vel)
   s.nod_release_at=now+90
 def _handle_cc_mode(s,now,active,pitch_deg,roll_deg,dyn,pressure):
  if now-s.last_cc_at<40:return
  s.last_cc_at=now
  cutoff=clamp(int(((roll_deg--40)*127)/(40--40)),0,127)
  mod=clamp(int(((pitch_deg--32)*127)/(32--32)),0,127)
  expr=pressure if s.trig_mode in (1,4,5) else clamp(40+dyn//5,0,127)
  s.send_cc_filtered(s.channel,74,cutoff)
  s.send_cc_filtered(s.channel,1,mod)
  s.send_cc_filtered(s.channel,11,expr)
  if s.trig_mode==0:s.send_cc_filtered(s.channel,64,127 if active else 0)
 def _handle_drone_mode(s,struck,note,octave,vel,pitch_deg,roll_deg):
  if struck:
   if s.drone_latched:
    if s.drone_note>=0:
     s.send_midi(msg_note_off(s.channel,s.drone_note,0),redundant=True)
     if (s.channel,s.drone_note) in s.active_notes:s.active_notes.remove((s.channel,s.drone_note))
    s.drone_latched=False
    s.drone_note=-1
   else:
    bass_oct=max(1,octave-1)
    s.drone_note=scale_note(s.scale_idx,0,bass_oct,0)
    s.drone_latched=True
    s.play_notes(s.channel,(s.drone_note,),clamp(vel-18,45,110))
  outside=abs(roll_deg)>=11 or abs(pitch_deg)>=11
  if outside and s.drone_latched:
   if note!=s.drone_melody_note:
    old=s.drone_melody_note
    s.play_notes(s.channel,(note,),vel)
    if old>=0 and old!=s.drone_note:
     s.send_midi(msg_note_off(s.channel,old,0),redundant=True)
     if (s.channel,old) in s.active_notes:s.active_notes.remove((s.channel,old))
    s.drone_melody_note=note
  elif s.drone_melody_note>=0:
   old=s.drone_melody_note
   if old!=s.drone_note:
    s.send_midi(msg_note_off(s.channel,old,0),redundant=True)
    if (s.channel,old) in s.active_notes:s.active_notes.remove((s.channel,old))
   s.drone_melody_note=-1
 def _update_neopixel(s,step_idx,oct_idx,playing):
  if s.np is None:return
  if s.muted or not playing:rgb=(4,8,16) if not s.muted else (0,0,0)
  else:
   r=clamp(12+oct_idx*10,0,52)
   g=clamp(8+(step_idx*6)%44,0,52)
   b=clamp(48-oct_idx*8,8,52)
   rgb=(r,g,b)
  for i in range(3):s.np[i]=rgb
  s.np.show()
 def render_hud(s,now,step_idx,oct_idx,playing):
  s._update_neopixel(step_idx,oct_idx,playing)
  if now<s._hud_until:return
  display.clear()
  if s.muted:
   display.set_pixel(2,2,3)
   return
  n_steps=max(1,len(SCALES[s.scale_idx][1])-1)
  n_octs=max(1,6-2)
  x=clamp((step_idx*4)//n_steps,0,4)
  y=clamp(4-((oct_idx*4)//n_octs),0,4)
  bright=9 if playing else 4
  display.set_pixel(x,y,bright)
  if playing:display.set_pixel(0,0,3)
 def step(s):
  now=running_time()
  s.poll_buttons(now)
  ax,ay,az=accelerometer.get_values()
  rx,ry,rz=orient_axes(ax,ay,az)
  mag=int(math.sqrt(rx*rx+ry*ry+rz*rz))
  dyn=abs(mag-1024)
  dx=rx-s.prev_ax
  dy=ry-s.prev_ay
  dz=rz-s.prev_az
  jerk=abs(dx)+abs(dy)+abs(dz)
  s.prev_ax,s.prev_ay,s.prev_az=rx,ry,rz
  raw_pitch,raw_roll=compute_pitch_roll(rx,ry,rz)
  rel_pitch=raw_pitch-s.zero_pitch
  rel_roll=raw_roll-s.zero_roll
  s.f_pitch=s.f_pitch*0.65+rel_pitch*0.35
  s.f_roll=s.f_roll*0.65+rel_roll*0.35
  oct_idx=s.oct_q.update(s.f_pitch)
  step_idx=s.note_q.update(s.f_roll)
  octave=2+oct_idx
  note=scale_note(s.scale_idx,step_idx,octave,0)
  active,struck,vel,pressure=s.read_trigger(now,s.f_pitch,s.f_roll,dyn,jerk)
  if s.mode==0:s._handle_gate_mode(now,active,struck,note,vel,pressure,s.f_roll)
  elif s.mode==1:s._handle_legato_mode(now,active,note,vel,s.f_pitch,s.f_roll)
  elif s.mode==2:s._handle_nod_mode(now,active,note,dyn,jerk)
  elif s.mode==3:s._handle_chord_mode(active,step_idx,octave,vel,dyn,pressure)
  elif s.mode==4:s._handle_arp_mode(now,active,step_idx,octave,vel,s.f_pitch)
  elif s.mode==5:s._handle_drum_mode(now,active,struck,s.f_pitch,s.f_roll,dyn,jerk,dx,dy)
  elif s.mode==6:s._handle_cc_mode(now,active,s.f_pitch,s.f_roll,dyn,pressure)
  elif s.mode==7:s._handle_drone_mode(struck,note,octave,vel,s.f_pitch,s.f_roll)
  s.send_heartbeat(now)
  s.render_hud(now,step_idx,oct_idx,bool(s.active_notes) or (s.mode==6 and active))
def init_radio():
 radio.on()
 radio.config(length=16,queue=16,channel=7,power=6,address=1969383796,group=202,data_rate=radio.RATE_2MBIT,)
def main():
 init_radio()
 hat=HatInstrument()
 hat.configure_trigger_pin()
 display.show(Image.MUSIC_QUAVER)
 sleep(500)
 hat.calibrate(running_time())
 if 0<=-1<=127:hat.send_midi(msg_program(hat.channel,-1))
 while True:
  hat.step()
  sleep(20)
if __name__=="__main__":main()
