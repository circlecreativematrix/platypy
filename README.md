# Description
This is the third iteration of my music exploration. My first was called JavaMaml , second was called python IntNote and DoubleNote. This one is called Platypy. This one is in working state but takes some setup. The next iteration called Music-Station and Music Central are more stable. 

# Roadmap 
- I would like to get this outputting to standard_note and possibly nbef. Taking this in layers is helpful.
- I would like to maintain here, and add features to standard_note and build on that layer. 

# Getting started. 
## Installation
- Install Python 3.13.1
- use a virtual env with `python3 -m venv venv`
- activate virtual env
    - on windows `.\venv\Scripts\Activate.ps1`
    - on OSX or Linux: `source venv/bin/activate`
- pip install -r requirements.txt
## Running

### Windows 
- run `start.ps1` and modify to set your driver/port correctly
```bash
python src/MamlReader.py --list-drivers
```
then run with the --use-driver being the quoted port in your drivers. 
```
python src/MamlReader.py --input ./examples/proper_posh.yaml --use-driver 'loopMIDI Port 1`
```
- note: [LoopMidi](https://www.tobias-erichsen.de/software/loopmidi.html) by Tobias Erichsen is what I'm using for midi on windows. I would like to eventually get it working on WSL, and there might be portforwarding involved. Right now, this works if python is installed on windows directly. WSL can generate midi , but the ports for midi are obscured for live out. 
- for running midi out: 
```
 python src/MamlReader.py --input ./examples/proper_posh.yaml  --output "stuff.mid"
```
- note: please choose either midi `--output` or `--use-driver` not both, there is a quirk where it plays the live `--use-driver` notes an octave above when doing both. 



