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
        self.timed_data = []
        self.melodies = []
        self.current_melody = []
        self.use_note_beats = True
        self.left_right_split_note = self.convert.midi_note['c4']# todo , split hands, monitor rests and notes_in_play on each. 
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
        for i in range(0, len(self.melodies)):
            song.append('recording.'+str(i))
        yaml.dump( {'header': self.header, 'melody': self.melodies, 
            'songs': [{'channel':1, 'name':'record_song', 'song': song }]},f)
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
       
    def handle_time_note_off(self,msg, notes_in_play, note_times, start_time):
        end_time = time.time()   
        chord_mode =  len(notes_in_play) >=3    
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
                self.timed_data.append(item)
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
            self.timed_data.append(item) 
            if msg.note in notes_in_play:   
                notes_in_play.remove(msg.note)
     
   
      
                        
    def handle_time_note_on(self,msg, notes_in_play, note_times, start_time):
        end_time = time.time()  
        notes_in_play.append(msg.note)
        print(notes_in_play, 'notes in play')
        note_times[msg.note] = {'midi_note':msg.note, 'msec': end_time -start_time , 'ch':msg.channel, 'vol': msg.velocity}

  
       

    def main(self,header, name='IAC_DRIVER b1', use_note_beats = True):
        #print('hit_main')
        self.header = header or self.header
        self.use_note_beats = use_note_beats
        start_time = time.time()
        rest_start = None
        notes_in_play = []
        note_times = {}
        first_run = True
        try:
            print('play your shift melody note')
            print('todo, handle rests and white space')
            with mido.open_input(name) as inport:
                for msg in inport:
                    
                    if not hasattr(msg, 'note'):
                        continue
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
         
                    if msg.type == 'note_on' and msg.velocity > 0:
                        if rest_start:
                            print('hit rest')
                            rest_dur = time.time() - rest_start
                            self.timed_data.append({'midi_note':-1, 'note':-22 ,'dur': rest_dur*1000 , 'vol': 0})
                            rest_start = None
                        self.handle_time_note_on( msg,notes_in_play,note_times,start_time)
                    if msg.type == 'note_off' or msg.velocity == 0:
                        print('notes in play', notes_in_play)
                        self.handle_time_note_off( msg,notes_in_play,note_times,start_time)
                    if len(notes_in_play) ==0:
                        if rest_start == None:
                             rest_start = time.time()
                
                   
                
        except KeyboardInterrupt:
            print('keyboard interrupt')
    def add_to_melody(self):
        notes = copy.deepcopy(self.timed_data)
        if not len(notes):
            return
        self.melodies.append({"type":"process_notes", 'name': 'recording.'+str(len(self.melodies)), 'notes':notes })
        self.timed_data = [] 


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
class RecordHandler:
    def __init__(self):
        self.input_path = "./recorded.json" 
        self.output_path= "./out.yaml"
        self.header =   {'start_key': "c6",
            'key_type': "major",
            'halfstep_offset': 5,
            'tempo': 120}
        self.convert = ConvertNote()
        self.convert.set_start_note(self.header['start_key'])
        self.convert.set_key_type(self.header['key_type'])

    def get_halfstep(self, in_letter):
        halfstep = 0
        if len(in_letter) == 3:
            if in_letter[2] == '#':
                halfstep = 1
            else: 
                halfstep = -1
        return halfstep

    ''' this converts midi_notes to numbers on a scale'''
    def find_note(self, midi_note, force_key= True):
        # convert midi_note to letter
        in_letter = self.convert.midi_to_letter[midi_note]
        start_letter = self.header['start_key']
        # get octave d5 
        in_octave = int(in_letter[1])
        start_octave = int(start_letter[1])
        
        diff_octave = in_octave-start_octave 

        in_halfstep = self.get_halfstep(in_letter)
        start_halfstep = self.get_halfstep(start_letter)
        
        # this can be sped up by calculating octaves, then only checking that side of the octave. 
        # also can be sped up by calculating the diff between ascii letters and then using that as the
        # start point
        found = None
        for i in range(0,8):
                # check + i 
              
                check = self.convert.midi_to_letter[self.convert.handle_key_type(i , 0 )]
               
                if check[0] == in_letter[0]:
                    found = i
                    if not force_key and len(in_letter) == 3:
                        if len(check) == 3:
                            if check[2] == in_letter[2]:
                                found = i 
                            if check[2] == '#' and in_letter[2] == '@':
                                found = i + (self.header['halfstep_offset'] - 2)*.1 # put halfstep_offset in tenths place
                            if check[2] == '@' and in_letter[2] == '#':
                                found = i + (self.header['halfstep_offset'] + 2)*.1 # put halfstep_offset in tenths place
                        if len(check) == 2:
                                if in_letter[2] == '@':
                                    found = i + (self.header['halfstep_offset'] -1)*.10
                                if in_letter[2] == '#':
                                    found = i + (self.header['halfstep_offset'] + 1)*.10
                    if not force_key and len(in_letter) == 2:
                         if len(check) == 2:
                            pass
                         if len(check) ==3 :
                            if check[2] == '@':
                                found = i + (self.header['halfstep_offset'] +1)*.10
                            if check[2] == '#':
                                found = i + (self.header['halfstep_offset'] -1)*.10
                    
                    #print(found, check, in_letter, 'compare')
                    break
                # check -i 
        # if not found:
        #         for i in range(-1, -8):
        #             # check + i 
        #             check = self.convert.midi_to_letter[self.convert.handle_key_type(i , 0 )]
        #             if check[0] == in_letter[0]:
        #                 found = i
        #                 break
        if not found:
            print('not found', in_letter )
        found = round(found +diff_octave * 7, 4)
        print(found, 'found!')
        #print(found , start_letter, in_letter)
        return found 
            # check -i 
   

    def handle_recording(self, path):
       
       f = open(path , "r")
       data = json.loads(f.read())
       f.close()
       note_output = []
       notes_start_end = {}
       for item in data['rec']:
         if type(item) == type([]):
            for chord_item in item:
                found = self.find_note(chord_item['note'])
                duration =  chord_item['dur']
                note_output.append({'hold': 1, 'note': found or 0, 'dur': duration*1000, 'ts': chord_item['ts']*1000, 'ch': chord_item['ch'], 'vol':chord_item['vol']})
         else:
                found = self.find_note(item['note'])
                duration =  item['dur']
                note_output.append({'note': found or 0, 'dur': duration*1000, 'ts': item['ts']*1000, 'ch': item['ch'], 'vol':item['vol']})
       melody = {}
       melody['name'] = "rec"
       melody['type'] = "default"
       melody['notes'] = note_output
       output = {}
       output['header'] = self.header
       output['melody']= [ melody]
       output['songs'] = [ {'channel': 1, 'song': ['rec', 'rec'] }]
       #print(yaml.dump(output))
       recorder = Recorder()
       recorder.write_file( self.output_path, yaml.dump(output))
       print("saved to", self.output_path)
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
