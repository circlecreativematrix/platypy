from ShowTime import ShowTime
import yaml
import sys
import mido
class MamlReader():
    def __init__(self):
        self.args = self.argsToDict()
        self.header = {}
        self.melodies = []
        self.melody_names = {}
        self.songs = []
        
        self.show = ShowTime()
        self.main()

    def load_maml(self, loaded_yaml):
        self.header = loaded_yaml['header']
        self.melodies = loaded_yaml['melody']
        for melody in self.melodies:
            name = melody['name']
            if melody.get('type') == "beat_and_notes":
                melody_out = self.notes_beats_to_notes(melody['notes'], melody['beats'], self.header['tempo'], 1)
                self.melody_names[name]= melody_out
            else:
                self.melody_names[name]= melody['notes']
        self.songs = loaded_yaml['songs']
      

    def handle_songs(self):
        song_out = []
        i = 0 
        for song in self.songs:
          
            song_data = {}
            song_data['header'] = self.header
            song_data['ch']= song.get('channel', 1)
            song_data['commands'] = []
            for key, val in song.items():
                if key == 'song':
                    for melody in val:
                        finder = self.melody_names.get(melody)
                        if finder:
                            for note in finder:
                                print('type!', note)
                                note['ch'] = song.get('channel', note.get('ch', 1))
                                song_data['commands'].append(note)
            song_out.append(song_data)
            i+=1
        return song_out

    def main(self):
        
        yaml_path= self.args.get('input')
        loaded_yaml = None
        if yaml_path:
            loaded_yaml = self.show.use_file(yaml_path)
            self.load_maml(loaded_yaml)
            note_datas= self.handle_songs()
            results = []
            output_port = mido.get_output_names()[0]
            port = mido.open_output(output_port)
            note_data = note_datas[0]['header']
            note_data['commands'] = []
            for song in note_datas:
                note_data['commands'] += song['commands']

            results.append(self.show.thread_on(port, note_data))


    def notes_beats_to_notes(self, notes, beats, tempo, chord = [1,2,3,4,5]):
        note_output = []
        if not tempo: 
            tempo = self.header.tempo
        if type(chord) == type(4):
            chord = [chord]
    
        i = 0 
        for note in notes:
            note_output.append( {
            "note" : note,
            **self.show.convert_beat_to_dur_single(beats[i%len(beats)], tempo),
            "chord": chord[i%len(chord)] 
            }
            )
            i +=1 
      
        return note_output

    def argsToDict(self):
        flags = {"input": False}
        results = {}
        for arg in sys.argv:
            if flags['input']:
                flags['input'] = False
                results['input'] = arg
                continue
            if arg =='--input' or arg=='-i':
                flags['input'] = True
                continue
        return results


if __name__ == '__main__':
    maml = MamlReader()
    maml.main()  