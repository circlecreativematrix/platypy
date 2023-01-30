import logging
import threading
from ruamel import yaml
from datetime import datetime
import mido
import fractions
import copy
import os
import math
import uuid
import time

rtmidi = mido.Backend('mido.backends.rtmidi')
from time import sleep
from ConvertNote import ConvertNote
from MidiHolder import MidiHolder
# datastamp unix epoch time millis
# note number to be played 50, etc
# channel it is to be played on.
# hold - next note will be played at same time
# ts will start that many after
# need to troubleshoot this one.
# beat or duration, beat overrides duration.
# note or midi_note, or  direct_note , note overrides midi_note, direct_note overrides all. 
# note, sharp or flat depending on negative or positive, offset + /- the current
# vol : 0-100
note_data = {"header": {"tempo": 120,  "halfstep_offset": 5,
                                "name": "test_obviously", "start_key": "c4#", "key_type": "major"},

             "commands": [
                 {"command": "change_start_key", "value": "c4"}, # todo 
                  {"command": "change_key_type", "value": "major"}, # todo
                  {"commmand": "sys_call", "value": "say 'hi'", "beat": [1.16,1.8]},
                         {"ts": 0, "dur": 250, "beat": [1, 4],  
                        "midi_note":66, "note": [8, 1, 0], "ch": 0, "hold": 0, "vol": 44},
                          {"ts": 10000, "dur": 2000,
                           "midi_note": 24, "ch": 0, "hold": 0},
                          {"ts": 0, "dur": 250, "midi_note": 35, "ch": 0, "hold": 0}]}
class ShowTime():
    def __init__(self, convert):
        self.start_buffer = []
        self.i = 0
        self.index = 0
        self.hold_off_notes = []
        self.hold_index = 1 
        self.sustain_hold = {}
        self.convert = convert
        self.start_time = time.time()
        self.midi = None #definied in MamlReader main, right before thread call
    
        
    def get_cur_time(self):
        dt = datetime.now().utcnow().timestamp()
        return dt*1000


    def use_file(self,path):
        with open(path, "r") as stream:
            try:
                return yaml.safe_load(stream)
            except yaml.YAMLError as exc:
                print(exc)


    def thread_system_call(self,call, time, ignore_logging = False):
        if time < 0 : 
            time = 0
        sleep(time)
        #print('syscall thread ossystem')
        os.system(call)
        if not ignore_logging:
            print( 'sys_call:',self.index, call)
            self.index +=1
        return

    def play_note_wait_midi(self,tempo, msg_in, time_sec, ignore_logging = False, name="_", channel_number= None):
        
        #dur_tick = int(self.midi.sec_to_ticks(time_sec,tempo))
        if type(msg_in) == type([]):
            i = 0
            #print('midi', msg_in[2], dur_tick)
            for msg in msg_in:
                
                #add_note(self,            track, note_midi, dur_sec, velocity = 64,is_chord = False ,channel = 1):
                print(msg.note, 'msgnote')
                self.midi.add_note(channel_number,msg.note,time_sec, is_chord=False, velocity = msg.velocity)
                if not ignore_logging:
                    print("midifile",name, 'note:',self.index, self.convert.midi_to_letter[msg.note])
            #$sleep(time)
                # if i == 2:
                #     exit()
                i+=1
            return
        else:
            #add_note(self,track, note_midi, dur_sec, velocity = 64,is_chord = False ,channel = 1):
            self.midi.add_note(channel_number,msg_in.note,time_sec, velocity = msg_in.velocity)
            if(msg_in.type == "note_on"):
                self.index +=1 
            if not ignore_logging:
                print("midifile-single",name, 'note:',self.index, self.convert.midi_to_letter[msg_in.note])
            #sleep(time)
           # Msg off goes here. I think it was 
        return

    def play_note_wait_live(self,msg, time, port, ignore_logging, name):
        if type(msg) == type([]):
            for message in msg:
                port.send(message)
                if not ignore_logging:
                    print(name, 'note:',self.index, self.convert.midi_to_letter[message.note], message)
            sleep(time)
        else:
            port.send(msg)
            if(msg.type == "note_on"):
                self.index +=1 
            if not ignore_logging:
                print(name, 'note:',self.index, self.convert.midi_to_letter[msg.note], msg)
            sleep(time)
            #msg_off = copy.deepcopy(msg)
            msg.velocity = 0
            if not ignore_logging:
                print(name, 'note:',self.index, self.convert.midi_to_letter[msg.note], msg)
            port.send(msg)

    def play_note_wait(self,tempo, msg, time, port, ignore_logging = False, name="_", track_midi=None):
        if track_midi is not None:
            
            self.play_note_wait_midi(tempo, msg, time, ignore_logging, name, track_midi)
        if port is not None:
            self.play_note_wait_live(msg, time, port, ignore_logging, name)
        return

    def calculate_note(self, note, is_broadcast, convert):
            
            header = note_data.get('header', {})
            note_to_key = header.get("note_to_key", None)
            halfstep_offset = header.get('halfstep_offset', None)
            pass_note = None
            print(type(note), note, 'noterr')
            name = note.get('name', None)
            beat = note.get('beat', None)
            named = note.get('named', None)
            #flags = note.get('fl', None)
        
            ch = note.get("ch", 1)
            command = note.get('command', None)
        
            chord_group = note.get("chord_group", None)
            current_hold = note.get("hold", 0)
            if named:
                note['midi_note'] = convert.midi_note[named]
            if beat: 
                note  = {**note , **self.convert_beat_to_dur_single(beat, header['tempo'])}

            if note.get("midi_note", None) == -1:
                # a rest has appeared!
                return [{"dur":note.get("dur", 0), "msg": mido.Message('note_off', note=66, channel=ch-1, velocity = 0 )  }]

            # if note.get("ts", 0):
            #     raise Exception ( "ts for definite time not implemented yet! ")
            
            if command and command == "sys_call":
                #print('called', command)
                call = note.get('value', None)
                if is_broadcast:
                    return [{"dur": 0 , "call": self.thread_system_call, "args": [call, 700/1000]}]
                
            note_in = note.get("note", None)
            if note_in != None:
                if note_to_key:
                    note_in = note_to_key.get(str(note_in),note_in)
                    if(type(note_in) == type([])):
                        note_in = note_in[self.i%len(note_in)]
                if note_in % 1 :
                    note['half_steps'] = self.handle_decimal(note_in, halfstep_offset)
                    #print(note['half_steps'], 'halfsteps')
                pass_note = self.convert.handle_key_type(note_in, note.get('half_steps', 0))%127
                ##print(pass_note, 'pass_note, final note', note.get('half_steps', 0))
            else:
                pass_note = note.get("midi_note", None)
                if not pass_note:
                     raise Exception ( "gotta have some note! midi_note or note ", note)

            msg = mido.Message('note_on', note=min(pass_note,127), channel=ch-1, velocity= int(note.get("vol", 65)))
            msg_off = mido.Message('note_on', note=pass_note, channel=ch-1, velocity = 0 )

            sustain = note.get("sustain", None)
            if sustain: 
                if sustain == 1: 
                    self.sustain_hold[pass_note] = msg_off
                if sustain == 2: # clear sustained items 
                    for _,v in self.sustain_hold.items():
                        if port:
                            print('sustainpeeps')
                            #self,tempo, msg, time, port, ignore_logging = False, name="_", track_midi=None):
                            self.play_note_wait(header['tempo'],v, 0,port,False, name, None)
                            #    self.play_note_wait( header['tempo'],chord_buffer,chord_dur/1000,port,False, note.get('name'),track_midi)

                            port.send(v)
                    self.sustain_hold = {}
            return [{"dur": note.get("dur", 0), "msg": msg , "hold" : current_hold, "chord_group": chord_group, "sustain": sustain}]
            
          
    def send_accurate(self, port, note):
        print('note1!', note)
        msg =  mido.Message( type=note.get('midi_type'), note=min(note.get('note'),127), channel=note['ch']-1, velocity= int(note.get("vol", 65)))
        port.send(msg)
        return 

    def play_accurate(self, port, note_data, index, track_midi):
        # this assumes everything is sorted by ts.
        for i in range(index, len(note_data['commands'])):
            last_index = i
            current_time = time.time()
            current_song_time = current_time - self.start_time
            note = note_data['commands'][i]
            if note.get('type') != "accurate":
                return i

            note['note'] = self.convert.handle_key_type(note['note'], note.get('half_steps', 0))%127
            if track_midi:
                 self.midi.add_note_accurate(track_midi,note['note'],note['ts'], velocity = note['vol'])
            else:
                while current_song_time < note.get('ts', 0):
                    sleep(.0001)
                    current_time = time.time()
                    current_song_time = current_time - self.start_time
                self.send_accurate(port, note )
        return len(note_data['commands'])     
          
            

    def thread_on(self, port, note_data, track_midi = None, is_broadcast=True,):
        self.start_time = time.time()
        header = note_data.get('header', {})
        start_key = header.get("start_key", None)
        key_type = header.get("key_type", None)
        if start_key:
            self.convert.set_start_note(start_key)
        if key_type:
            self.convert.set_key_type(key_type)
        current_chord_group = None
        chord_dur = None
        chord_buffer = []
        chord_buffer_off = []
        return_notes = []
        i = 0 
        while i < len(note_data['commands']):
        
            print('i is', i)
            note = note_data['commands'][i]
            print(note, 'note')
            if note.get('type') == 'accurate':
                i = self.play_accurate(port, note_data,i, track_midi)
                print('i isss', i)
                continue 
            note_results = self.calculate_note(note, is_broadcast, self.convert)
            return_notes += note_results
            for item in note_results:
                chord_group = item.get("chord_group", None)
                msg = item.get("msg")
                dur = item.get("dur")
                sustain = item.get('sustain', 0)
                    
                if current_chord_group != chord_group:
                    if len(chord_buffer) > 0:
                        
                        # play_note_wait(self,tempo,          msg,            time,       port, ignore_logging = False, name="_", track_midi=None):
                        self.play_note_wait( header['tempo'],chord_buffer,chord_dur/1000,port,False, note.get('name'),track_midi)

                        if not sustain or sustain == 0 or sustain == 2:
                           
                            #print(msg.note, 'offpeeps')
                            self.play_note_wait( header['tempo'],chord_buffer_off,0,port,False, note.get('name'),track_midi)
                            
                            chord_buffer_off = []
                        chord_buffer = []
                        chord_dur = None

                        
                    current_chord_group = chord_group
                if chord_group:
                    if chord_group == current_chord_group:
                        chord_buffer.append(msg)
                        if not chord_dur:
                            chord_dur = dur
                        msg_off = copy.deepcopy(msg)
                        msg_off.velocity = 0
                        chord_buffer_off.append(msg_off)
                elif msg:
                    print('portyy', port) 
                    self.play_note_wait( header['tempo'],msg,dur/1000,port,False, note.get('name'),track_midi)
                 
                else:
                    raise Exception("whadya know, someting wong with mido player")
                # if not chord_group and msg:
                #     self.play_note_wait(msg, dur/1000, port, False, note.get('name'))
            i +=1
            # pump the chord_buffer if anything is left
        if len(chord_buffer) > 0:
            print('play from buffer')
            self.play_note_wait(header['tempo'],chord_buffer,dur/1000,port,False, note.get('name'),track_midi)
            if not sustain or sustain == 0 or sustain == 2 or sustain == 3:
                self.play_note_wait(header['tempo'],chord_buffer_off,0,port,False, note.get('name'),track_midi)
                chord_buffer_off = [] 
            chord_buffer = []
        return return_notes

    def handle_decimal(self, note_in, halfstep_offset = 0):
        minus = 1
        if note_in < 0: 
            minus = -1
        remaining = note_in % 1

        if remaining > 0:
            tenths = math.floor(round(remaining, 2) * 10)
            if tenths and halfstep_offset: 
                #print('halfsies', tenths, (tenths- halfstep_offset)*minus )
                return (tenths- halfstep_offset)*minus
            if tenths:
                return tenths*minus
                
            
        return 0

    def convert_duration_to_beat(self,duration, bpm, threshold= 0.01):
        #250 ms 
        bps = bpm / 60.0
        spb = 1/ bps # seconds per beat
        mspb = 1000 * spb # ms per beat
        fraction =  fractions.Fraction(float(duration /mspb) )
        fraction_threshold = fractions.Fraction(float(round(math.ceil(duration+threshold) /mspb,2)) )
        if fraction == 1:
            return "1.1"

        if len(str(fraction)) > len(str(fraction_threshold)):
            fraction = fraction_threshold
        return str(fraction).replace('/', '.')

    def convert_beat_to_dur_single(self, beat, bpm):
        bps = bpm / 60.0
        spb = 1/ bps # seconds per beat
        mspb = 1000 * spb # ms per beat
        # get first 
        # get second
        str_beat = str(beat).split(".")
        # assuming no non-decimal numbers
        # assuming last is not zero
        ##print(str_beat, 'beat')
        fraction = int(str_beat[0])/float(str_beat[1]) 
        if fraction < 0 : 
            # its a rest if its negative! 
            ##print('added_midi_note -1 ')
            #"dur": fraction * mspb *4*-1,
            return {"dur": fraction * mspb *4*-1, "midi_note": -1}
        else:
            return {"dur": fraction * mspb*4 }


    def convert_beat_to_dur(self, obj, bpm):
        beat = obj.get('beat', None)
        if not beat: 
            return 1
        bps = bpm / 60.0
        spb = 1/ bps # seconds per beat
        mspb = 1000 * spb # ms per beat
        # get first 
        # get second
        str_beat = str(beat).split(".")
        # assuming no non-decimal numbers
        # assuming last is not zero
        fraction = int(str_beat[0])/float(str_beat[1])
       
        if fraction < 0 : 
            # its a rest if its negative! 
            obj["midi_note"] = -1
            ##print('added_midi_note -1 ')
            del obj['note']
            obj['dur'] =  fraction * mspb *-1
        else:
            obj['dur'] =  fraction * mspb 

    def convert_list_beats_to_durs(self, list_notes, tempo ):
        for obj in list_notes:
            self.convert_beat_to_dur(obj, tempo) 
            if(obj.get('note', None) is not None) and obj['note'] != '':
                obj['note'] = int(obj['note'])

    def convert_to_proper_list(self, list_notes, tempo):
        return {"header": {"tempo": tempo, "start_key":"d4", "key_type": 'harmonic_minor'},
                            "name": "", "commands": [*list_notes]}

    def chord_maker(self, item, hold = None):
        chord = item.get('chord', None)
        if chord == None:
            print('not_chord')
            return [item]
        root = item.get('note', None)
   

        chord = int(chord)
        if root == None:
            print('not_root')
            return [item]
        result_data = []
        type = {}
        chord_group = str(uuid.uuid4())
        chord_notes = self.convert.chord_format(root,chord )
       
        for i in range(0,len(chord_notes)):
            inner_note = copy.deepcopy(item)
            inner_note['note']= float(chord_notes[i])
            inner_note['chord_group'] = chord_group
            ## deprecated hold, todo :remove this
            if hold or item.get("hold"):
                inner_note['hold'] = self.hold_index
            result_data.append(inner_note)
        self.hold_index +=1 
        return result_data


    def add_read_chords(self, list_data, hold = 1):
        results = []
        for item in list_data:
            if item.get('chord', None) and item.get('note', None):
                # get data for chord maker 
                results += self.chord_maker(item, hold)
            else:
                results.append(item)
        return results


if __name__ == "__main__":
    show = ShowTime()
    note_data = {"header": {"tempo": 120, "signature": [4, 4],
                        "name": "test_obviously", "key": ["c4$", "major"]},
                "commands": [{ "dur": 250, "note": 11},
                            { "dur": 250, 
                            "note": 1, "ch": 0, "hold": 0, "vol": 44},
                            { "dur": 250, 
                            "midi_note":0, "note": 2, "ch": 0, "hold": 0, "vol": 44},
                            { "dur": 250, 
                            "midi_note":0, "note": 3, "ch": 0, "hold": 0, "vol": 44},
                            { "dur": 250, 
                            "midi_note":0, "note": 4, "ch": 0, "hold": 0, "vol": 44},
                            { "dur": 250, 
                            "midi_note":0, "note": 5, "ch": 0, "hold": 0, "vol": 44},
                            { "dur": 250, 
                            "midi_note":0, "note": 6, "ch": 0, "hold": 0, "vol": 44},
                            { "dur": 250, 
                            "midi_note":0, "note": 7, "ch": 0, "hold": 0, "vol": 44},
                            { "dur": 250, 
                            "midi_note":0, "note": 8, "ch": 0, "hold": 0, "vol": 44},
                            { "dur": 250, 
                            "midi_note":0, "note": 9, "ch": 0, "hold": 0, "vol": 44},
                            { "dur": 250, 
                            "midi_note":0, "note": 10, "ch": 0, "hold": 0, "vol": 44},
                            { "dur": 250, 
                            "midi_note":0, "note": 11, "ch": 0, "hold": 0, "vol": 44},
                            ]}


    format = "%(asctime)s: %(message)s"
    logging.basicConfig(format=format, level=logging.INFO,
                        datefmt="%H:%M:%S")

  
    logging.info("Main    : before creating thread")
    output_port = mido.get_output_names()[0]
    #print(mido.get_output_names(), 'output port')
    port = mido.open_output(output_port)
    #print(output_port)
    x = threading.Thread(target=show.thread_on, args=(port, note_data,))

    logging.info("Main    : before running thread")
    x.start()

    logging.info("Main    : wait for the thread to finish")
    # x.join()
    logging.info("Main    : all done")
    #print("length",len(note_data["commands"]))
    sleep(10)
