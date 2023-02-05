import yaml
import sys
sys.path.append('./src')
from MamlReader import MamlReader 
class HiLevel:
    # convert notes to yaml , output yaml , then input it into MamlReader 
    def __init__(self):
        self.current_out = {}
        self.maml = MamlReader()
        pass
    def add_song(self, maml, name, song, channel= 1, other_keys = {}):
        maml['songs'].append({ "name": name, "song":song, "channel": channel, **other_keys })

    def add_melody(self,maml, name, notes=[], type_in = "note_beats", other_keys = {}):
        maml['melody'].append({ "name": name, "type":type_in, "notes": notes, **other_keys })

    def make_header(self, in_yaml={}, key = "c6", key_type = 'major_penta', tempo=120, ):
        in_yaml['header'] = {'tempo': tempo, 'start_key': key , 'key_type': key_type, 'name': 'syscall_example'}
    def make_sample(self):
     return {'header': {'tempo': 120, 'start_key': 'c1', 'key_type': 'major', 'name': 'syscall_example'}, 
      'melody': [], 
    'songs': []}
    def generate_notes_with_count(self, in_yaml = {}):
        if not in_yaml.get('header', None):
            self.generate_header(in_yaml)


    def load_yaml(self, path):
        with open(path, 'r') as file:
            documents = yaml.full_load(file)
            # for item, doc in documents.items():
            #     print(item, ":", doc)
            return documents

    def out_yaml(self,data, path= r'./tmp_maml.yaml'):        
        with open(path , 'w') as file:
            documents = yaml.dump(data, file)

    def main(self):
        out_path = "../dat/hi.yaml"
        #print(self.load_yaml("../dat/syscall_example.yaml"))
        maml = self.make_sample()
        self.make_header(maml,key = 'c6', key_type = 'major_penta', tempo = 120)
        # add_melody(maml, name, notes=[], type_in = "note_beats", other_keys = {}):
        self.add_melody(maml,name= "intro_chords",       notes=["-4:1.8 -4:1.8 -4:1.8 -4:1.8 -4:1.8 -4:1.8 -4:1.8 -4:1.8 -4:1.8 -4:1.8 -4:1.8 -4:1.8 @-3.2", '%3 1:1.4 3 5' ,'%3 -1:1.4 1 4' ,'%3 0:1.4 2 4'  ], other_keys={'octave': -2})
        self.add_melody(maml,name= "up_053",       notes=["0:1.8","3","5","3","5","3","0","3","5","3","5","3"], other_keys={'octave': -1})
        self.add_melody(maml,name= "down_402",     notes=["4:1.8","0","2","0","2","0","2","4","0","2","0","2"], other_keys={'octave': -1})
        self.add_melody(maml,name= "up_042",       notes=["0:1.8","2","4","2","4","2","0","2","4","2","4","2"], other_keys={'offset': [-7], "octave":-1})
        self.add_melody(maml,name= "up_042_offset",notes=["0:1.8","2","4","2","4","2","0","2","4","2","4","2"], other_keys={'offset': [-7]})

        # self.add_song(maml,name= "song1",song=[ 'intro_chords',{ "off":[4], 'mel': ['intro_chords']},{ "off":[-3], 'mel': ['intro_chords']}, {"mult":3 , "off": [1,4,4,0, 0],"mel":['down_402', "up_042","up_042_offset"]}], channel = 1)
        song2 = [ 'intro_chords',{ "off":[-3], 'mel': ['intro_chords']},
        {'off': [3], "mel": 'down_402'},
        {'off': [-5], "mel": ['down_402', 'up_053']}, 
        {"mult":4, 'off': [-2], "mel": 'down_402'}
        ]
        self.add_song(maml, name="song2", song= song2, channel=2)
        self.out_yaml(maml, out_path )
        self.maml.args = {'input': out_path, 'driver': 'IAC_DRIVER b1'}
        self.maml.main()
if __name__ == '__main__':
    hi = HiLevel()
    hi.main()  