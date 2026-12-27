import radio
from microbit import (Image,button_a,button_b,display,pin0,pin1,pin2,running_time,sleep,uart,)
def clamp(val,lo,hi):
 if val<lo:return lo
 if val>hi:return hi
 return val
def msg_note_on(chan,note,vel):return bytes((144|(chan&0x0F),clamp(int(note),0,127),clamp(int(vel),0,127),))
def msg_note_off(chan,note,vel=0):return bytes((128|(chan&0x0F),clamp(int(note),0,127),clamp(int(vel),0,127),))
def msg_cc(chan,cc,val):return bytes((176|(chan&0x0F),clamp(int(cc),0,127),clamp(int(val),0,127),))
def msg_all_notes_off(chan):return msg_cc(chan,123,0)
def msg_all_sound_off(chan):return msg_cc(chan,120,0)
def expected_midi_len(status_byte):
 hi=status_byte&0xF0
 if hi==192 or hi==208:return 2
 if hi in (128,144,160,176,224):return 3
 return 0
def is_valid_midi_msg(data):
 if not data:return False
 status=data[0]
 if (status&0x80)==0:return False
 want=expected_midi_len(status)
 if want==0 or len(data)!=want:return False
 for i in range(1,want):
  if data[i]&0x80:return False
 return True
def unpack_frame(raw):
 if not raw or len(raw)<5:return None
 if raw[0]!=176:return None
 plen=raw[3]
 if len(raw)!=5+plen:return None
 chk=0
 for i in range(4+plen):chk^=raw[i]
 if chk!=raw[4+plen]:return None
 hat_id=(raw[1]>>4)&0x0F
 pkt_type=raw[1]&0x0F
 seq=raw[2]
 payload=bytes(raw[4:4+plen])
 return (hat_id,pkt_type,seq,payload)
HAT_CHANNEL_MAP={}
class MidiReceiver:
 def __init__(s):
  s.last_seq={}
  s.last_seen={}
  s.active_notes={}
  s.hat_telemetry={}
  s.rssi=-90
  s.led_off_at=0
  s.last_note_x=-1
  s.last_note_y=-1
  s.note_dot_until=0
  s.transpose_oct=0
  s._hud_until=0
  s._ab_handled=False
  s._ext_panic_prev=False
 def init_uart(s):
  if 'usb_raw' in ("usb","usb_raw"):uart.init(baudrate=115200,bits=8,parity=None,stop=1)
  else:uart.init(baudrate=31250,bits=8,parity=None,stop=1,tx=pin0)
 def write_midi(s,data,now):
  if not is_valid_midi_msg(data):return
  if 'usb_raw'=="usb":uart.write(bytes((0xAA,len(data)))+data)
  else:uart.write(data)
  pin1.write_digital(1)
  s.led_off_at=now+35
 def _rewrite_channel_and_transpose(s,hat_id,data):
  status=data[0]
  hi=status&0xF0
  chan=status&0x0F
  if hat_id in HAT_CHANNEL_MAP and chan!=9:chan=HAT_CHANNEL_MAP[hat_id]&0x0F
  elif False and chan!=9:chan=hat_id&0x0F
  if hi in (144,128) and chan!=9 and s.transpose_oct!=0:
   note=clamp(data[1]+s.transpose_oct*12,0,127)
   return bytes((hi|chan,note,data[2]))
  if chan!=(status&0x0F):return bytes((hi|chan,))+data[1:]
  return data
 def _track_note_state(s,hat_id,data,now):
  status=data[0]
  hi=status&0xF0
  chan=status&0x0F
  if hat_id not in s.active_notes:s.active_notes[hat_id]=set()
  if hi==144 and data[2]>0:
   note=data[1]
   s.active_notes[hat_id].add((chan,note))
   s.last_note_x=(note%12)*5//12
   s.last_note_y=clamp(4-((note//12)-2),0,4)
   s.note_dot_until=now+220
  elif hi==128 or (hi==144 and data[2]==0):s.active_notes[hat_id].discard((chan,data[1]))
 def release_hat_notes(s,hat_id,now,send_cc_panic=True):
  held=s.active_notes.get(hat_id)
  channels_touched=set()
  if held:
   for chan,note in list(held):
    s.write_midi(msg_note_off(chan,note,0),now)
    channels_touched.add(chan)
   held.clear()
  if send_cc_panic:
   if not channels_touched:channels_touched.add(hat_id&0x0F)
   for chan in channels_touched:s.write_midi(msg_all_notes_off(chan),now)
 def panic_all(s,now):
  for hat_id in list(s.active_notes.keys()):s.release_hat_notes(hat_id,now,send_cc_panic=False)
  for ch in range(16):
   s.write_midi(msg_all_notes_off(ch),now)
   s.write_midi(msg_all_sound_off(ch),now)
  s._flash_banner("!",now)
 def send_test_chord(s,now):
  s._flash_banner("T",now)
  for note in (60,64,67):
   s.write_midi(msg_note_on(0,note,105),now)
   sleep(120)
   s.write_midi(msg_note_off(0,note,0),now+120)
   sleep(30)
 def _flash_banner(s,text,now):
  display.show(text,delay=220,wait=False)
  s._hud_until=now+max(400,len(text)*260)
 def handle_packet(s,raw,rssi,now):
  frame=None
  if raw and raw[0]==176:frame=unpack_frame(raw)
  elif raw and len(raw)>3 and raw[3]==176:frame=unpack_frame(raw[3:])
  if frame is None:return False
  hat_id,pkt_type,seq,payload=frame
  s.rssi=rssi
  s.last_seen[hat_id]=now
  prev_seq=s.last_seq.get(hat_id,-1)
  if seq==prev_seq:return False
  s.last_seq[hat_id]=seq
  if pkt_type==1:
   if not is_valid_midi_msg(payload):return False
   out_msg=s._rewrite_channel_and_transpose(hat_id,payload)
   s._track_note_state(hat_id,out_msg,now)
   s.write_midi(out_msg,now)
   return True
  if pkt_type==3:
   if payload and payload[0]==0xFF:s.panic_all(now)
   else:s.release_hat_notes(hat_id,now,send_cc_panic=True)
   return True
  if pkt_type==2:
   if len(payload)>=4:s.hat_telemetry[hat_id]=(payload[0],payload[1],payload[2],payload[3])
   return True
  return False
 def check_watchdogs(s,now):
  for hat_id,seen_at in list(s.last_seen.items()):
   if now-seen_at>2500:
    if s.active_notes.get(hat_id):s.release_hat_notes(hat_id,now,send_cc_panic=True)
 def poll_controls(s,now):
  a=button_a.is_pressed()
  b=button_b.is_pressed()
  ext_panic=pin2.read_digital()==0
  if ext_panic and not s._ext_panic_prev:s.panic_all(now)
  s._ext_panic_prev=ext_panic
  if a and b:
   if not s._ab_handled:
    s._ab_handled=True
    button_a.was_pressed()
    button_b.was_pressed()
    s.send_test_chord(now)
   return
  if not a and not b:
   if s._ab_handled:
    button_a.was_pressed()
    button_b.was_pressed()
   s._ab_handled=False
  if button_a.was_pressed() and not s._ab_handled:s.panic_all(now)
  if button_b.was_pressed() and not s._ab_handled:
   s.panic_all(now)
   if s.transpose_oct==0:
    s.transpose_oct=1
    s._flash_banner("+",now)
   elif s.transpose_oct==1:
    s.transpose_oct=-1
    s._flash_banner("-",now)
   else:
    s.transpose_oct=0
    s._flash_banner("0",now)
 def render_hud(s,now):
  if now>=s.led_off_at:pin1.write_digital(0)
  if now<s._hud_until:return
  display.clear()
  any_link=False
  for seen_at in s.last_seen.values():
   if now-seen_at<=2500:
    any_link=True
    break
  if any_link:
   bars=clamp((s.rssi+100)//11,1,5)
   for x in range(bars):display.set_pixel(x,4,3)
  active_count=0
  for held in s.active_notes.values():active_count+=len(held)
  if active_count>0 or now<s.note_dot_until:
   if 0<=s.last_note_x<=4 and 0<=s.last_note_y<=3:display.set_pixel(s.last_note_x,s.last_note_y,9)
   else:display.set_pixel(2,1,9)
 def step(s):
  now=running_time()
  while True:
   pkt=radio.receive_full()
   if pkt is None:break
   raw,rssi,_ts=pkt
   s.handle_packet(raw,rssi,now)
  s.check_watchdogs(now)
  s.poll_controls(now)
  s.render_hud(now)
def init_radio():
 radio.on()
 radio.config(length=16,queue=16,channel=7,power=6,address=1969383796,group=202,data_rate=radio.RATE_2MBIT,)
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
if __name__=="__main__":main()
