# AUTO-GENERATED STANDALONE BUILD from firmware/receiver/main.py
# Preset: receiver-harmoneasy-usb
# Paste directly into https://python.microbit.org/ or flash with uflash/Thonny.

import radio
from microbit import (
Image,
button_a,
button_b,
display,
pin0,
pin1,
pin2,
running_time,
sleep,
uart,
)
MAGIC=0xB0
PKT_MIDI=0x01
PKT_HEARTBEAT=0x02
PKT_PANIC=0x03
PKT_SYNC=0x04
RADIO_CHANNEL=7
RADIO_GROUP=202
RADIO_ADDRESS=0x75626974
RADIO_POWER=6
RADIO_LENGTH=16
RADIO_QUEUE=16
MIDI_NOTE_OFF=0x80
MIDI_NOTE_ON=0x90
MIDI_POLY_AT=0xA0
MIDI_CC=0xB0
MIDI_PROGRAM=0xC0
MIDI_CHAN_AT=0xD0
MIDI_PITCH_BEND=0xE0
CC_MOD_WHEEL=1
CC_VOLUME=7
CC_EXPRESSION=11
CC_SUSTAIN=64
CC_FILTER_CUTOFF=74
CC_ALL_SOUND_OFF=120
CC_RESET_ALL=121
CC_ALL_NOTES_OFF=123
DRUM_CHANNEL=9
DRUM_KICK=36
DRUM_SNARE=38
DRUM_CLOSED_HH=42
DRUM_OPEN_HH=46
DRUM_LOW_TOM=45
DRUM_MID_TOM=47
DRUM_CRASH=49
DRUM_RIDE=51
SCALES=(
("MAJ",(0,2,4,5,7,9,11,12)),
("MIN",(0,2,3,5,7,8,10,12)),
("PMA",(0,2,4,7,9,12,14,16)),
("PMI",(0,3,5,7,10,12,15,17)),
("BLU",(0,3,5,6,7,10,12,15)),
("DOR",(0,2,3,5,7,9,10,12)),
("CHR",(0,1,2,3,4,5,6,7,8,9,10,11,12)),
)
MODE_GATE=0
MODE_LEGATO=1
MODE_NOD=2
MODE_CHORD=3
MODE_ARP=4
MODE_DRUM=5
MODE_CC=6
MODE_DRONE=7
MODE_NAMES=("GAT","LEG","NOD","CHD","ARP","DRM","CC","DRN")
GM_PRESETS=(
("ORG",19),
("SAW",81),
("PAD",89),
("EPN",4),
("MRB",12),
("BRS",61),
("CHR",52),
("BAS",38),
)
TRIG_SWITCH=0
TRIG_FSR=1
TRIG_INERTIA=2
TRIG_AUTO=3
TRIG_MIC=4
TRIG_OPTICAL=5
TRIG_NAMES=("SW","FSR","INR","AUT","MIC","OPT")
def clamp(val,lo,hi):
 if val<lo:
  return lo
 if val>hi:
  return hi
 return val
def msg_note_on(chan,note,vel):
 return bytes((
 MIDI_NOTE_ON|(chan&0x0F),
 clamp(int(note),0,127),
 clamp(int(vel),0,127),
 ))
def msg_note_off(chan,note,vel=0):
 return bytes((
 MIDI_NOTE_OFF|(chan&0x0F),
 clamp(int(note),0,127),
 clamp(int(vel),0,127),
 ))
def msg_cc(chan,cc,val):
 return bytes((
 MIDI_CC|(chan&0x0F),
 clamp(int(cc),0,127),
 clamp(int(val),0,127),
 ))
def msg_program(chan,prog):
 return bytes((
 MIDI_PROGRAM|(chan&0x0F),
 clamp(int(prog),0,127),
 ))
def msg_chan_aftertouch(chan,pressure):
 return bytes((
 MIDI_CHAN_AT|(chan&0x0F),
 clamp(int(pressure),0,127),
 ))
def msg_pitch_bend(chan,value_14bit):
 v=clamp(int(value_14bit),0,16383)
 lsb=v&0x7F
 msb=(v>>7)&0x7F
 return bytes((MIDI_PITCH_BEND|(chan&0x0F),lsb,msb))
def msg_all_notes_off(chan):
 return msg_cc(chan,CC_ALL_NOTES_OFF,0)
def msg_all_sound_off(chan):
 return msg_cc(chan,CC_ALL_SOUND_OFF,0)
def expected_midi_len(status_byte):
 hi=status_byte&0xF0
 if hi==MIDI_PROGRAM or hi==MIDI_CHAN_AT:
  return 2
 if hi in (MIDI_NOTE_OFF,MIDI_NOTE_ON,MIDI_POLY_AT,MIDI_CC,MIDI_PITCH_BEND):
  return 3
 return 0
def is_valid_midi_msg(data):
 if not data:
  return False
 status=data[0]
 if (status&0x80)==0:
  return False
 want=expected_midi_len(status)
 if want==0 or len(data)!=want:
  return False
 for i in range(1,want):
  if data[i]&0x80:
   return False
 return True
def pack_frame(pkt_type,payload,seq=0,hat_id=0):
 if payload is None:
  payload=b""
 plen=len(payload)
 if plen>11:
  raise ValueError("Payload exceeds 11 bytes")
 hdr_id=((hat_id&0x0F)<<4)|(pkt_type&0x0F)
 seq_b=seq&0xFF
 out=bytearray(5+plen)
 out[0]=MAGIC
 out[1]=hdr_id
 out[2]=seq_b
 out[3]=plen
 chk=MAGIC^hdr_id^seq_b^plen
 for i in range(plen):
  b=payload[i]
  out[4+i]=b
  chk^=b
 out[4+plen]=chk
 return bytes(out)
def unpack_frame(raw):
 if not raw or len(raw)<5:
  return None
 if raw[0]!=MAGIC:
  return None
 plen=raw[3]
 if len(raw)!=5+plen:
  return None
 chk=0
 for i in range(4+plen):
  chk^=raw[i]
 if chk!=raw[4+plen]:
  return None
 hat_id=(raw[1]>>4)&0x0F
 pkt_type=raw[1]&0x0F
 seq=raw[2]
 payload=bytes(raw[4:4+plen])
 return (hat_id,pkt_type,seq,payload)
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
 intervals=(0,2,4,6) if add_seventh else(0,2,4)
 notes=[]
 for iv in intervals:
  raw_idx=degree+iv
  oct_shift=raw_idx//base_len
  deg_in_oct=raw_idx%base_len
  midi_n=(octave+1+oct_shift)*12+root_offset+steps[deg_in_oct]
  notes.append(clamp(midi_n,0,127))
 return tuple(notes)
OUTPUT_MODE='usb_raw'
WATCHDOG_TIMEOUT_MS=2500
MAP_HAT_ID_TO_CHANNEL=False
HAT_CHANNEL_MAP={}
ACTIVITY_LED_MS=35
class MidiReceiver:
 def __init__(self):
  self.last_seq={}
  self.last_seen={}
  self.active_notes={}
  self.hat_telemetry={}
  self.rssi=-90
  self.led_off_at=0
  self.last_note_x=-1
  self.last_note_y=-1
  self.note_dot_until=0
  self.transpose_oct=0
  self._hud_until=0
  self._ab_handled=False
  self._ext_panic_prev=False
 def init_uart(self):
  if OUTPUT_MODE in ("usb","usb_raw"):
   uart.init(baudrate=115200,bits=8,parity=None,stop=1)
  else:
   uart.init(baudrate=31250,bits=8,parity=None,stop=1,tx=pin0)
 def write_midi(self,data,now):
  if not is_valid_midi_msg(data):
   return
  if OUTPUT_MODE=="usb":
   uart.write(bytes((0xAA,len(data)))+data)
  else:
   uart.write(data)
  pin1.write_digital(1)
  self.led_off_at=now+ACTIVITY_LED_MS
 def _rewrite_channel_and_transpose(self,hat_id,data):
  status=data[0]
  hi=status&0xF0
  chan=status&0x0F
  if hat_id in HAT_CHANNEL_MAP and chan!=9:
   chan=HAT_CHANNEL_MAP[hat_id]&0x0F
  elif MAP_HAT_ID_TO_CHANNEL and chan!=9:
   chan=hat_id&0x0F
  if hi in (MIDI_NOTE_ON,MIDI_NOTE_OFF) and chan!=9 and self.transpose_oct!=0:
   note=clamp(data[1]+self.transpose_oct*12,0,127)
   return bytes((hi|chan,note,data[2]))
  if chan!=(status&0x0F):
   return bytes((hi|chan,))+data[1:]
  return data
 def _track_note_state(self,hat_id,data,now):
  status=data[0]
  hi=status&0xF0
  chan=status&0x0F
  if hat_id not in self.active_notes:
   self.active_notes[hat_id]=set()
  if hi==MIDI_NOTE_ON and data[2]>0:
   note=data[1]
   self.active_notes[hat_id].add((chan,note))
   self.last_note_x=(note%12)*5//12
   self.last_note_y=clamp(4-((note//12)-2),0,4)
   self.note_dot_until=now+220
  elif hi==MIDI_NOTE_OFF or (hi==MIDI_NOTE_ON and data[2]==0):
   self.active_notes[hat_id].discard((chan,data[1]))
 def release_hat_notes(self,hat_id,now,send_cc_panic=True):
  held=self.active_notes.get(hat_id)
  channels_touched=set()
  if held:
   for chan,note in list(held):
    self.write_midi(msg_note_off(chan,note,0),now)
    channels_touched.add(chan)
   held.clear()
  if send_cc_panic:
   if not channels_touched:
    channels_touched.add(hat_id&0x0F)
   for chan in channels_touched:
    self.write_midi(msg_all_notes_off(chan),now)
 def panic_all(self,now):
  for hat_id in list(self.active_notes.keys()):
   self.release_hat_notes(hat_id,now,send_cc_panic=False)
  for ch in range(16):
   self.write_midi(msg_all_notes_off(ch),now)
   self.write_midi(msg_all_sound_off(ch),now)
  self._flash_banner("!",now)
 def send_test_chord(self,now):
  self._flash_banner("T",now)
  for note in (60,64,67):
   self.write_midi(msg_note_on(0,note,105),now)
   sleep(120)
   self.write_midi(msg_note_off(0,note,0),now+120)
   sleep(30)
 def _flash_banner(self,text,now):
  display.show(text,delay=220,wait=False)
  self._hud_until=now+max(400,len(text)*260)
 def handle_packet(self,raw,rssi,now):
  frame=None
  if raw and raw[0]==MAGIC:
   frame=unpack_frame(raw)
  elif raw and len(raw)>3 and raw[3]==MAGIC:
   frame=unpack_frame(raw[3:])
  if frame is None:
   return False
  hat_id,pkt_type,seq,payload=frame
  self.rssi=rssi
  self.last_seen[hat_id]=now
  prev_seq=self.last_seq.get(hat_id,-1)
  if seq==prev_seq:
   return False
  self.last_seq[hat_id]=seq
  if pkt_type==PKT_MIDI:
   if not is_valid_midi_msg(payload):
    return False
   out_msg=self._rewrite_channel_and_transpose(hat_id,payload)
   self._track_note_state(hat_id,out_msg,now)
   self.write_midi(out_msg,now)
   return True
  if pkt_type==PKT_PANIC:
   if payload and payload[0]==0xFF:
    self.panic_all(now)
   else:
    self.release_hat_notes(hat_id,now,send_cc_panic=True)
   return True
  if pkt_type==PKT_HEARTBEAT:
   if len(payload)>=4:
    self.hat_telemetry[hat_id]=(payload[0],payload[1],payload[2],payload[3])
   return True
  return False
 def check_watchdogs(self,now):
  for hat_id,seen_at in list(self.last_seen.items()):
   if now-seen_at>WATCHDOG_TIMEOUT_MS:
    if self.active_notes.get(hat_id):
     self.release_hat_notes(hat_id,now,send_cc_panic=True)
 def poll_controls(self,now):
  a=button_a.is_pressed()
  b=button_b.is_pressed()
  ext_panic=pin2.read_digital()==0
  if ext_panic and not self._ext_panic_prev:
   self.panic_all(now)
  self._ext_panic_prev=ext_panic
  if a and b:
   if not self._ab_handled:
    self._ab_handled=True
    button_a.was_pressed()
    button_b.was_pressed()
    self.send_test_chord(now)
   return
  if not a and not b:
   if self._ab_handled:
    button_a.was_pressed()
    button_b.was_pressed()
   self._ab_handled=False
  if button_a.was_pressed() and not self._ab_handled:
   self.panic_all(now)
  if button_b.was_pressed() and not self._ab_handled:
   self.panic_all(now)
   if self.transpose_oct==0:
    self.transpose_oct=1
    self._flash_banner("+",now)
   elif self.transpose_oct==1:
    self.transpose_oct=-1
    self._flash_banner("-",now)
   else:
    self.transpose_oct=0
    self._flash_banner("0",now)
 def render_hud(self,now):
  if now>=self.led_off_at:
   pin1.write_digital(0)
  if now<self._hud_until:
   return
  display.clear()
  any_link=False
  for seen_at in self.last_seen.values():
   if now-seen_at<=WATCHDOG_TIMEOUT_MS:
    any_link=True
    break
  if any_link:
   bars=clamp((self.rssi+100)//11,1,5)
   for x in range(bars):
    display.set_pixel(x,4,3)
  active_count=0
  for held in self.active_notes.values():
   active_count+=len(held)
  if active_count>0 or now<self.note_dot_until:
   if 0<=self.last_note_x<=4 and 0<=self.last_note_y<=3:
    display.set_pixel(self.last_note_x,self.last_note_y,9)
   else:
    display.set_pixel(2,1,9)
 def step(self):
  now=running_time()
  while True:
   pkt=radio.receive_full()
   if pkt is None:
    break
   raw,rssi,_ts=pkt
   self.handle_packet(raw,rssi,now)
  self.check_watchdogs(now)
  self.poll_controls(now)
  self.render_hud(now)
def init_radio():
 radio.on()
 radio.config(
 length=RADIO_LENGTH,
 queue=RADIO_QUEUE,
 channel=RADIO_CHANNEL,
 power=RADIO_POWER,
 address=RADIO_ADDRESS,
 group=RADIO_GROUP,
 data_rate=radio.RATE_2MBIT,
 )
def main():
 pin1.write_digital(0)
 pin2.read_digital()
 pin2.set_pull(pin2.PULL_UP)
 init_radio()
 rx=MidiReceiver()
 rx.init_uart()
 display.show(Image.TARGET)
 sleep(400)
 while True:
  rx.step()
  sleep(2)
if __name__=="__main__":
 main()
