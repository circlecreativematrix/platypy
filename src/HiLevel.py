import yaml
from MamlReader import MamlReader 
class HiLevel:
    # convert notes to yaml , output yaml , then input it into MamlReader 
    def __init__(self):
        self.current_out = {}
        self.maml = MamlReader()
        pass
    def make_header(self, in_yaml={}, key = "c1", key_type = 'major', tempo=120, ):
        in_yaml['header'] = {'tempo': tempo, 'start_key': key , 'key_type': 'key_type', 'signature': [4, 4], 'name': 'syscall_example'}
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
        self.out_yaml(self.make_sample(), out_path )
        self.maml.args = {'input': out_path, 'driver': 'IAC_DRIVER b1'}
        self.maml.main()
if __name__ == '__main__':
    hi = HiLevel()
    hi.main()  