import mido 
import signal
import sys
import copy
import json
#from ruamel import yaml
import uuid
import time
from ConvertNote import ConvertNote
from ShowTime import ShowTime

import sys
from pathlib import Path
import ruamel.yaml
ruamel.yaml.representer.RoundTripRepresenter.ignore_aliases = lambda x, y: True
class Recorder: 
    def __init__(self):
        self.convert = ConvertNote()
        self.show = ShowTime(self.convert)
        self.data= []
        self.timed_data = {'left': [], 'right': []}
        self.names = {'left': [], 'right': []}
        self.melodies = []
        self.current_melody = []
        self.use_accurate = True
        self.use_note_beats = True
        self.left_right_split_note = self.convert.midi_note['b4']# todo , split hands, monitor rests and notes_in_play on each. 
        self.use_accidental = True # if an accidental is hit, then ignore
        self.current_beat = "1.8" 
        self.path = "./recorded.yaml"
        self.header =   {'start_key': "c6",
            'key_type': "major",
            'halfstep_offset': 5,
            'tempo': 120}
        self.change_melodies_note = 94+25 
       
        self.convert.set_start_note(self.header['start_key'])
        self.convert.set_key_type(self.header['key_type'])
        self.note_to_beat = [[self.set_note_negative,'-'], 
                            [self.set_note_beat,"1.16"],
                            [self.set_note_beat,"1.8"], 
                            [self.set_note_beat,"1.4"],
                            [self.set_note_beat,"1.2"],
                            [self.set_note_beat,"1.1"]]
        self.offset = 94+25
        signal.signal(signal.SIGINT, self.handler)
    def set_note_negative(self, neg):
        print('current_beat', self.current_beat, type(self.current_beat))
        print('set negative')
        if self.current_beat[0] == "-":
            return
        self.current_beat = neg+self.current_beat  
    def set_note_beat(self, beat_str):
        print('set beat', beat_str)
        self.current_beat = beat_str

    def handler(self, one=None, two= None):
        yaml = ruamel.yaml.YAML()
        yaml.default_flow_style = False
        yaml.indent(mapping=2, sequence=4, offset=2)      
        print('hit handler', self.path, 'path')
        f = open(self.path, "w+")
        song = []
        #print(self.melodies, 'melodies!')

        yaml.dump( {'header': self.header, 'melody': self.melodies, 
            'songs': [{'channel':1, 'name':'record_song_left', 'song': self.names['left'] },
                        {'channel':2, 'name':'record_song_right', 'song': self.names['right'] }]},f)
        f.close()
        exit()
        
    def write_file(self,path, data):
        f = open(path, "w+")
        f.write(data)
        f.close()


    def read_file(self,path):
        f = open(path, "r+")
        data = f.read()
        f.close()
        return data
       
    def handle_time_note_off(self,side_name,msg, notes_in_play, note_times, start_time):
        end_time = time.time()   
        chord_mode =  len(notes_in_play) >=2    
        if chord_mode: 
            print('chord_mode')
            chord_group = str(uuid.uuid4())
            for note in copy.deepcopy(notes_in_play):
                
                item = copy.deepcopy(note_times[note])
                del note_times[note]
                notes_in_play.remove(item['midi_note'])
                if self.use_note_beats:
                    item['note'] = self.convert_midi_to_offset(note)[0]
                    if item.get('midi_note') and item.get('midi_note') != -1:
                        del item['midi_note']
                item['letter']= self.convert.midi_to_letter[note]
                ts = end_time - start_time
                #item['ts'] = end_time - start_time 
                #item['beat_count'] = self.show.convert_duration_to_beat(abs(item['ts'] - item['msec'])*1000,self.header['tempo'], .01)
                if item.get('msec'):
                    item['dur'] = abs(ts - item['msec'])*1000
                else:
                    item['dur'] = 111
                if item.get('msec'):
                    del item['msec']
                if item.get('ch'):
                    del item['ch']
                #item['is_chord'] = 1
                item['chord_group'] = chord_group
                #chord_out.append( item )
                self.timed_data[side_name].append(item)
            return
        else:
            print(note_times)
            if not note_times.get(msg.note):
                return
            item = copy.deepcopy(note_times[msg.note])
            del note_times[msg.note]
            print(item, 'item')
            print(note_times, 'note_times')
            if not item:
                print('no note times')
                return
            if self.use_note_beats:
                item['note'] = self.convert_midi_to_offset(msg.note)[0]
                if item.get('midi_note') and item.get('midi_note') != -1:
                    del item['midi_note']
            item['letter']= self.convert.midi_to_letter[msg.note]
            ts = end_time - start_time
                #item['ts'] = end_time - start_time
                #item['beat_count'] =  self.show.convert_duration_to_beat(abs(item['ts'] - item['msec'])*1000, self.header['tempo'], .01)
            
            item['dur']= abs(ts - item['msec'])*1000
            del item['msec']
            del item['ch']
            item['is_chord'] = 0
            self.timed_data[side_name].append(item) 
            if msg.note in notes_in_play:   
                notes_in_play.remove(msg.note)
     
   
      
                        
    def handle_time_note_on(self,msg, notes_in_play, note_times, start_time):
        end_time = time.time()  
        notes_in_play.append(msg.note)
        print(notes_in_play, 'notes in play')
        note_times[msg.note] = {'midi_note':msg.note, 'msec': end_time -start_time , 'ch':msg.channel, 'vol': msg.velocity}

  
       
    def  handle_accurate(self,msg, notes_in_play,note_times,side_name,start_time ):
        if not hasattr(msg, 'note'):
            return
        #if self.handle_current_beat(msg):
        #    return
        if msg.type == 'note_on' and msg.velocity > 0:
            notes_in_play.append(msg.note)
            note = {'note': self.convert_midi_to_offset(msg.note)[0], 'midi_note':msg.note, 'midi_type': 'note_on' ,'type': 'accurate', 'ts': abs(start_time - time.time()),'ch':msg.channel, 'vol': msg.velocity}
            self.timed_data[side_name].append(note)
            note_times[msg.note] = note
        if msg.type == 'note_off' or msg.velocity == 0:
            notes_in_play.remove(msg.note)
            note = {'note': self.convert_midi_to_offset(msg.note)[0], 'midi_note':msg.note, 'midi_type': 'note_off' , 'type': 'accurate', 'ts': abs(start_time - time.time()),'ch':msg.channel, 'vol': msg.velocity}
            if note_times.get(msg.note):
                item = note_times[msg.note]
                item['dur'] = abs(note['ts'] - item['ts'])*1000# todo untested 
                del note_times[msg.note]
            self.timed_data[side_name].append(note) 
            
        # if len(side['notes_in_play']) ==0:
        #     if side['rest_start'] == None:
        #         side['rest_start'] = time.time()
                
    def main(self,header, name='IAC_DRIVER b1', use_note_beats = True):
        #print('hit_main')
        self.header = header or self.header
        self.use_note_beats = use_note_beats
        start_time = time.time()
        side_name = 'right'
        state = {}
        state['left'] = {"notes_in_play": [], "note_times":{}, 'rest_start': None, }
        state['right'] ={"notes_in_play": [], "note_times":{}, 'rest_start': None, }
        #notes_in_play = []
        #note_times = {}
        first_run = True
        side ={}
        try:
            print('play your shift melody note')
            print('todo, handle rests and white space')
            with mido.open_input(name) as inport:
                for msg in inport:
                   
                    if not hasattr(msg, 'note'):
                        continue
                    if msg.note < self.left_right_split_note:
                        side_name ='left'
                       

                    else:
                        side_name = 'right'
                    side = state[side_name]
                    
                    if first_run:
                        self.change_melodies_note = msg.note
                        
                        print('your melody note is', self.convert.midi_to_letter[self.change_melodies_note])
                        print('now play your melody!Hit that note everytime you want a new melody!')
                        print("your exit note is 1 below that at",self.convert.midi_to_letter[self.change_melodies_note-1] )
                        first_run = False
                        continue 
           
                    print(msg)
                    if self.handle_current_beat(msg):
                        continue
                    if self.use_accurate:
                        self.handle_accurate(msg,side['notes_in_play'],side['note_times'],side_name, start_time)
                        continue 
                        
                    if msg.type == 'note_on' and msg.velocity > 0:
                        if side['rest_start']:
                            rest_dur = time.time() - side['rest_start']
                            self.timed_data[side_name].append({'midi_note':-1, 'note':-22 ,'dur': rest_dur*1000 , 'vol': 0})
                            side['rest_start'] = None
                        self.handle_time_note_on( msg,side['notes_in_play'],side['note_times'],start_time)
                    if msg.type == 'note_off' or msg.velocity == 0:
                        print('notes in play', side['notes_in_play'])
                        self.handle_time_note_off( side_name,msg,side['notes_in_play'],side['note_times'],start_time)
                    if len(side['notes_in_play']) ==0:
                        if side['rest_start'] == None:
                             side['rest_start'] = time.time()
                
                   
                
        except KeyboardInterrupt:
            print('keyboard interrupt')
    def add_to_melody(self):
        notes_left = copy.deepcopy(self.timed_data['left'])
        notes_right = copy.deepcopy(self.timed_data['right'])
        
        if not len(notes_left) and  not len(notes_right) :
            return
        num =str(len(self.melodies))
        if len(notes_left):
            type_note = notes_left[0].get('type', None) or 'process_notes'
            self.melodies.append({"type":type_note, 'name': 'recording.left'+num, 'notes':notes_left })
        if len(notes_right): 
            type_note = notes_right[0].get('type', None) or 'process_notes'
            self.melodies.append({"type":type_note, 'name': 'recording.right'+num, 'notes':notes_right })
        self.names['left'].append( 'recording.left'+num)
        self.names['right'].append('recording.right'+num)
        self.timed_data = {'left':[], 'right': []} 


    def handle_current_beat(self, msg): 
        if not hasattr(msg, 'note'):
            return "PASS_ON_THIS_NOTE"
        if msg.note == self.change_melodies_note -1:
            self.add_to_melody()
            self.handler()
            exit()
        if msg.note == self.change_melodies_note:
            print('melody note hit!' )
            self.add_to_melody()
            return "PASS_ON_THIS_NOTE"
        find_note = abs(self.offset-msg.note)
        if len(self.note_to_beat) >find_note:
            print('made it handled', len(self.note_to_beat))
            call = self.note_to_beat[find_note]
            call[0](call[1])
            return "PASS_ON_THIS_NOTE"
        return None
    def convert_midi_to_offset(self, midi_note):
        in_letter = self.convert.midi_to_letter[midi_note]
        return [self.convert.named_note_offset(in_letter,0, self.use_accidental),in_letter]
    
    def argsToDict(self):
        flags = {"header": False, 'driver': False, 'output': False}
        results = {'use_note_beats': True}
        #print(sys.argv)
        for arg in sys.argv:
            if flags['header']:
                flags['header'] = False
                results['header'] = arg
                continue
            if flags['output']:
                flags['output'] = False
                results['output'] = arg
                continue
            if flags['driver']:
               
                flags['driver'] = False
                results['driver'] = arg
                continue
            if arg =='--use-duration' or arg=='-i':
                
                results['use_note_beats'] = False
                continue
            if arg =='--header' or arg=='-r':
                
                flags['header'] = True
                continue
            if arg=='--use-driver':
                flags['driver'] = True
                continue
            if arg =='--list-drivers' or arg == '-l':
                #mido.set_backend('mido.backends.rtmidi')
                print( mido.get_input_names())
                exit()
            if arg=='--output':
                flags['output'] = True
                continue
                
        ##print(results)
        return results

if __name__ == '__main__':
    record = Recorder()
    args = record.argsToDict()
    if args.get('output', None):
        record.path = args.get('output')
    maml = None
    if args.get('header', None): 
        maml = yaml.safe_load(record.read_file(args['header'])) 
    if not maml:
       
        record.main(header = None, name = args['driver'], use_note_beats = args.get('use_note_beats', True))
    else: 
        record.main(header = maml.get('header'), name = args['driver'], use_note_beats =  args.get('use_note_beats', True))  
    
    # handler = RecordHandler()
    # handler.handle_recording(handler.input_path) 
