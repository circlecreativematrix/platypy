import mido 
from time import sleep
msg = mido.Message('note_on', note=60)
output_port = mido.get_output_names()[1]
print(output_port)
port = mido.open_output(output_port)
if port.closed:
    print("Yup, it's closed.")
port.send(msg)
port.send(msg)
port.send(msg)
sleep(7)
port.send(msg)
sleep(1)