import yaml
#from ruamel.yaml import YAML
#yaml=YAML(typ='safe')
import uuid
from time import sleep
from MamlReader import MamlReader 
class HiLevel:
    # convert notes to yaml , output yaml , then input it into MamlReader 
    def __init__(self):
        self.current_out = {}
        self.maml = MamlReader()
        pass

    def make_sample(self):
     return {'header': {'tempo': 120, 'start_key': 'c1', 'key_type': 'major', 'signature': [4, 4], 'name': 'syscall_example'}, 
      'melody': [
        {'name': 'first', 'type': 'syscall', 'call': 'say 1'}, 
        {'name': 'second', 'type': 'syscall', 'call': 'say second'}, 
        {'name': 'third', 'type': 'beat_and_notes', 'beats': [1.1], 'notes': [[6, 9, 12]]}, 
        {'name': 'fourth', 'type': 'beat_and_string', 'beats': [1.4], 'notes': '4444'}, 
        {'name': '-', 'type': 'beat_and_notes', 'beats': [1.1], 'notes': [0]}, 
        {'name': 'base', 'type': 'beat_and_notes', 'beats': [1.1], 'notes': [-13, -12, -16, -15, -13, -16]}, 
        {'name': '-', 'type': 'beat_and_notes', 'beats': [1.1], 'notes': [0]}, 
        {'name': '.', 'type': 'beat_and_notes', 'beats': [1.2], 'notes': [7]}, 
        {'name': '/', 'type': 'beat_and_notes', 'beats': [1.1], 'notes': [14]}, 
        {'name': ' ', 'type': 'beat_and_notes', 'beats': [1.4], 'notes': [-7]}], 
    'songs': [{'channel': 4, 'song': ['third', 'first', 'fourth', 'second']}]}
    
    def make_header(self, start_key  = "c5", key_type = "major"):
        return {'tempo': 120, 'start_key': start_key, 'key_type': key_type, 'signature': [4, 4], 'name': 'syscall_example'}

    def make_song(self,songs, channels=[1], ):
        return_songs = []
        i = 0
        for song in songs: 
            return_songs.append({'channel': channels[i%len(channels)] , 'song': song})
            i+=1
        return return_songs

    def make_melody(self, name, notes, beats, sustain=0):
        return {'name': name, 'sustain': sustain, 'type': 'beat_and_notes', 'beats': beats, 'notes': notes} 
    
    def make_syscall(self, name, call):
        return  {'name': name, 'type': 'syscall', 'call': call}

    def generate_melody(self):
        d = {}
        melodies = []
        names = []
        for i in range(1,100):
            name = str(uuid.uuid4())
            melodies.append(self.make_syscall(name, "say @"+ str(i)))
            names.append(name)
            for j in range(0,4):
                name = str('n'+str(i)+str(j))
                melodies.append(self.make_melody(name, [j%1<<5], [1.4], 1))
                names.append(name)
        return [melodies, names]

    def load_yaml(self, path):
        with open(path, 'r') as file:
            documents = yaml.full_load(file)
            # for item, doc in documents.items():
            #     print(item, ":", doc)
            return documents

    def out_yaml(self,data, path= r'./tmp_maml.yaml'):        
        with open(path , 'w') as file:
            yaml.dump(data, file,sort_keys=False, default_flow_style=None)

    def main(self):
        out_path = "../dat/hi.yaml"
        #print(self.load_yaml("../dat/syscall_example.yaml"))
        sample= self.make_sample()
        [melodies, names ] = self.generate_melody()
        print(melodies)
    
        sample['header'] = self.make_header("c5", "major")
        sample['melody'] = melodies
        sample['songs'] = self.make_song([names],[0])
        self.out_yaml(sample, out_path )
        self.maml.args = {'input': out_path, 'driver': 'IAC_DRIVER b1'}
        self.maml.main()
if __name__ == '__main__':
    hi = HiLevel()
    hi.main()  