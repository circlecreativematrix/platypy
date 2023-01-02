import logging
import threading
import yaml
from datetime import datetime
import mido
import os
import math
rtmidi = mido.Backend('mido.backends.rtmidi')
from time import sleep
from ConvertNote import ConvertNote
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
    def __init__(self):
        self.start_buffer = []
        self.i = 0
        self.index = 0
        self.hold_index = 1 
        self.sustain_hold = {}
        self.convert = ConvertNote()
        self.channel_times = {1: 0, 2: 0, 3: 0, 4: 0}
        self.start_time = self.get_cur_time()
        ##print(start_time)
        # 7:29 -7:34, took about a minute to startup, but that was probably going through all the
        # assuming only 5 channels
        for i in range(0, 7):
            self.channel_times[i] = self.start_time
    def start(self):
        for thread in self.start_buffer:
            if not thread.is_alive():
                 thread.start()
        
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

    def thread_waiting(self,msg, time, port, ignore_logging = False, name="_"):

        sleep(time)
        port.send(msg)
        if(msg.type == "note_on"):
            self.index +=1 
        if not ignore_logging:
            print(name, 'note:',self.index, self.convert.midi_to_letter[msg.note], msg)

        return


    def thread_on(self, port, note_data, is_broadcast=True):
        convert = ConvertNote()
        result = []
        header = note_data.get('header', {})
        start_key = header.get("start_key", None)
        key_type = header.get("key_type", None)
        note_to_key = header.get("note_to_key", None)
        halfstep_offset = header.get('halfstep_offset', None)
        #print("notekey", note_to_key)
        if start_key:
            convert.set_start_note(start_key)
        if key_type:
            convert.set_key_type(key_type)
        i = 0
     
        for note in note_data["commands"]:
            i+=1
            pass_note = None
            name = note.get('name', None)
            beat = note.get('beat', None)
            named = note.get('named', None)
            #flags = note.get('fl', None)
        
            ch = note.get("ch", 1)
            command = note.get('command', None)
            #print(note['command'], 'note_Data', note['value'],"value")
            wait = self.channel_times[ch%len(self.channel_times)]  # timestamp + this for start time
            current_hold = note.get("hold", 0)
            if named:
                note['midi_note'] = convert.midi_note[named]
            if beat: 
                note  = {**note , **self.convert_beat_to_dur_single(beat, header['tempo'])}
            if not current_hold :
                self.channel_times[ch] = wait + note.get("dur", 0)

            if note.get("midi_note", None) == -1:
                # a rest has appeared!
                continue

            if note.get("ts", 0):
                # place it start_time + ts ms  directly there,
                wait = (self.start_time + note["ts"])
            note_in = note.get("note", None)
            
        
            if note_in != None:
                if note_to_key:
                    note_in = note_to_key.get(str(note_in),note_in)
                    if(type(note_in) == type([])):
                        note_in = note_in[self.i%len(note_in)]
                if note_in % 1 :
                    note['half_steps'] = self.handle_decimal(note_in, halfstep_offset)
                    #print(note['half_steps'], 'halfsteps')
                pass_note = convert.handle_key_type(note_in, note.get('half_steps', 0))%127
                ##print(pass_note, 'pass_note, final note', note.get('half_steps', 0))
            else:
                pass_note = note.get("midi_note", None)
            wait = (wait - self.get_cur_time())/1000  # amount to wait
            if wait < 0:
                wait = 0
            ##print(note["vol"], "volume")
            
          
            if command and command == "sys_call":
                #print('called', command)
                call = note.get('value', None)
                if is_broadcast:
                    syscall = threading.Thread(target=self.thread_system_call, args=(call, wait-700/1000,))
                    syscall.start()
                continue
            else:
                msg = mido.Message('note_on', note=min(pass_note,127), channel=ch-1, velocity= int(note.get("vol", 64)))
                
                result.append(msg)
                x = threading.Thread(target=self.thread_waiting, args=(msg, wait, port,False,name,))
                msg_off = mido.Message('note_on', note=pass_note, channel=ch-1, velocity = 0 ) 
                result.append(msg_off)
                # wait this many before sending off note
                wait_off = wait + note.get("dur", 0)/1000 #-100/1000  # this 10*1000 is bogus but makes it not cutoff
                sustain = note.get("sustain", None)
                if sustain: 
                    if sustain == 1: 
                        self.sustain_hold[pass_note] = msg_off
                    if sustain == 2: # clear sustained items 
                        for k,v in self.sustain_hold.items():
                            port.send(v)
                        self.sustain_hold = {}
                else:
                    ##print(wait, wait_off, 'wait,waitoff', "diff", wait_off-wait)
                    off = threading.Thread(target=self.thread_waiting,
                                    args=(msg_off, wait_off, port, False,name,))
                    if is_broadcast:
                        self.start_buffer.append(off)
            if is_broadcast:
                self.start_buffer.append(x)
        return result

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

    # csv commands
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

    def chord_maker(self, item, hold = 1):
        root = item.get('note', None)
        if not root: 
            return []
        result_data = []
        type = {}
        type[1] = [root , root+ 2 , root+ 4 ]
        type[2] = [root, root+ 3, root+5 ]
        type[3] = [root -1 , root+1 , root+4 ]
        type[4] = [root -3 , root, root + 4 ] 
        type[5] = [root -7 , root-3, root ,root-3,root, root-3 ] 
        for i in range(0,len(type[int(item['chord'])])):
            inner_note ={
                "note": type[int(item['chord'])][i],
                "dur" : item['dur']
            }
            if(hold or item["hold"]):
                inner_note['hold'] = self.hold_index
            result_data.append(inner_note)
        self.hold_index +=1 
        return result_data


    def add_read_chords(self, list_data, hold = 1):
        results = []
        for item in list_data:
            if item.get('chord', '') != '' and item.get('note', None):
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
