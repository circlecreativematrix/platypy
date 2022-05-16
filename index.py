import logging
import threading
import yaml
from datetime import datetime
import mido
from time import sleep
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
note_data = {"header": {"tempo": 120, "signature": [4, 4],
                        "name": "test_obviously", "key": ["c4$", "major"]},
             "commands": [{"ts": 0, "dur": 250, "beat": [1, 4],  
                        "midi_note":66, "note": [8, 1, 0], "ch": 0, "hold": 0, "vol": 44},
                          {"ts": 10000, "dur": 2000,
                           "midi_note": 24, "ch": 0, "hold": 0},
                          {"ts": 0, "dur": 250, "midi_note": 35, "ch": 0, "hold": 0}]}
channel_times = {1: 0, 2: 0, 3: 0}


def get_cur_time():
    dt = datetime.now().utcnow().timestamp()
    return dt*1000


def use_file(path):
    with open(path, "r") as stream:
        try:
            return yaml.safe_load(stream)
        except yaml.YAMLError as exc:
            print(exc)


def thread_waiting(msg, time, port):

    sleep(time)
    port.send(msg)
    print('sending note on', msg)
    return


def thread_on(port, note_data):
   
    for note in note_data["commands"]:
        ch = note.get("ch", 0)
        wait = channel_times[ch%len(channel_times)]  # timestamp + this for start time
        if not note.get("hold", 0):
            channel_times[ch] = wait + note["dur"]
        if note.get("midi_note", -1) == -1:
            # a rest has appeared!
            continue

        if note.get("ts", 0):
            # place it start_time + ts ms  directly there,
            wait = (start_time + note["ts"])

        wait = (wait - get_cur_time())/1000  # amount to wait
        if wait < 0:
            wait = 0
        print(note["vol"], "volume")
        msg = mido.Message('note_on', note=note["midi_note"], channel=ch, velocity= int(note.get("vol", 64)))
        x = threading.Thread(target=thread_waiting, args=(msg, wait, port,))
        msg_off = mido.Message('note_off', note=note["midi_note"], channel=ch)
        # wait this many before sending off note
        wait_off = wait + note["dur"]/1000
        print(wait, wait_off, 'wait,waitoff', "diff", wait_off-wait)
        off = threading.Thread(target=thread_waiting,
                               args=(msg_off, wait_off, port,))
        off.start()
        x.start()


if __name__ == "__main__":
    note_data = use_file("dat.json")
    start_time = get_cur_time()
    print(start_time)
    # 7:29 -7:34, took about a minute to startup, but that was probably going through all the
    # assuming only 5 channels
    for i in range(0, 7):
        channel_times[i] = start_time

    format = "%(asctime)s: %(message)s"
    logging.basicConfig(format=format, level=logging.INFO,
                        datefmt="%H:%M:%S")
    logging.info("Main    : before creating thread")
    output_port = mido.get_output_names()[1]
    port = mido.open_output(output_port)
    print(output_port)
    x = threading.Thread(target=thread_on, args=(port, note_data,))

    logging.info("Main    : before running thread")
    x.start()

    logging.info("Main    : wait for the thread to finish")
    # x.join()
    logging.info("Main    : all done")
    print("length",len(note_data["commands"]))
    sleep(8)
