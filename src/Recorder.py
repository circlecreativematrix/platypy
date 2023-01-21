import mido 
import signal
import sys
import json
import yaml
import time
from ConvertNote import ConvertNote
class Recorder: 
    def __init__(self):
        self.data= []
        self.use_accidental = True # if an accidental is hit, then ignore
        self.current_beat = "1.8" 
        self.path = "./recorded.json"
        self.header =   {'start_key': "c6",
            'key_type': "major",
            'halfstep_offset': 5,
            'tempo': 120}
        self.convert = ConvertNote()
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

    def handler(self,one,two ):
        print('hit handler', self.path, 'path')
        self.write_file(self.path, json.dumps({'rec':self.data}))
        exit()
        
    def write_file(self,path, data):
        f = open(path, "w+")
        f.write(data)
        f.close()

    def main(self, name='IAC_DRIVER b1'):
        #print('hit_main')
        start_time = time.time()
        notes_in_play = []
        note_times = {}
        chord_mode = False
        
        try:
            with mido.open_input(name) as inport:
                for msg in inport:
                    if not hasattr(msg, 'note'):
                        continue
                    print(msg)
                    if self.handle_current_beat(msg):
                        continue
                    if msg.type == 'note_off':
                        continue
                    [note, letter] = self.convert_midi_to_offset(msg.note)
                    self.data.append({'note':note, 'midi_note': msg.note, 
                    'start_note':self.convert.midi_to_letter[self.convert.start_note], 
                    'letter': letter, 
                    'beat': self.current_beat, 
                    'ch':msg.channel, 
                    'vol': msg.velocity})
                
        except KeyboardInterrupt:
            print('keyboard interrupt')
                
    def handle_current_beat(self, msg): 
        if not hasattr(msg, 'note'):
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
    print(sys.argv)
    if len(sys.argv) == 2:
        if sys.argv[1] == "-r":
            record = Recorder()
            record.main()  
        if sys.argv[1] == "-p":
            pass
            # handler = RecordHandler()
            # handler.handle_recording(handler.input_path) 
    else:
        handler = RecordHandler()
        handler.handle_recording(handler.input_path)