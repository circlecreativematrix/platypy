
#!/usr/bin/env python
import json 
from ShowTime import ShowTime
import mido
import logging
from time import sleep
import threading
import random
#https://stackoverflow.com/questions/9004789/1000-digits-of-pi-in-python
show = ShowTime()
DIGITS = 1000

repeating = {"1/11**2" : [ "0.0082644628099173553719",22],
"1/3.3**2":["0.0918273645546372819100",22],
"1/9.4**2": ["0.01131733816206428248076052512449071978270710728836577636939791760977818017202354006337709370755998189225894069714803078315980081484834766862833861475780896333182435491172476233589859665006790402897238569488456315074694431869624264373019465821638750565866908103214124038026256224535989135355364418288818469895880488909008601177003168854685377999094612947034857401539157990040742417383431416930737890448166591217745586238116794929832503395201448619284744228157537347215934812132186509732910819375282933454051607062019013128112267994567677682209144409234947940244454504300588501584427342688999547306473517428700769578995020371208691715708465368945224083295608872793119058397464916251697600724309642372114078768673607967406066093254866455409687641466727025803531009506564056133997283838841104572204617473970122227252150294250792213671344499773653236758714350384789497510185604345857854232684472612041647804436396559529198732458125848800362154821186057039384336803983703033046627433227704843820733363512901765504753282028066998641919420552286102308736985061113626075147125396106835672249886826618379357175192394748755092802172928927116342236306020823902218198279764599366229062924400181077410593028519692168401991851516523313716613852421910366681756450882752376641014033499320959710276143051154368492530556813037573562698053417836124943413309189678587596197374377546401086464463558171118153010411951109099139882299683114531462200090538705296514259846084200995925758261656858306926210955183340878225441376188320507016749660479855138071525577184246265278406518786781349026708918062471706654594839293798098687188773200543232231779085559076505205975554549569941149841557265731100045269352648257129923042100497962879130828429153463105477591670439112720688094160253508374830239927569035762788592123132639203259393390674513354459031235853327297419646899049343594386600271616115889542779538252602987777274784970574920778632865550022634676324128564961521050248981439565414214576731552738795835219556360344047080126754187415119963784517881394296061566319601629696695337256677229515617926663648709823449524671797193300135808057944771389769126301493888637392485287460389316432775",2162]
}



def pi_digits(x):
    """Generate x digits of Pi."""
    k,a,b,a1,b1 = 2,4,1,12,4
    while x > 0:
        p,q,k = k * k, 2 * k + 1, k + 1
        a,b,a1,b1 = a1, b1, p*a + q*a1, p*b + q*b1
        d,d1 = a/b, a1/b1
        while d == d1 and x > 0:
            yield int(d)
            x -= 1
            a,a1 = 10*(a % b), 10*(a1 % b1)
            d,d1 = a/b, a1/b1

# digits = [str(n) for n in list(pi_digits(DIGITS))]
# print("%s.%s\n" % (digits.pop(0), "".join(digits)))
def explore_part_of_pi(start, end, digits, beats, tempo):
    results = []
    if start < 0 or end > len(digits):
        return []
    for j in range(start, end):
        results.append( {
        "note" : digits[j],
        **show.convert_beat_to_dur_single(beats[j%len(beats)], tempo)
        }
        )
    return results


def generate_pi_song():
    tempo = 105
    beats =  [1.4, 1.8 ,-1.8, 1.16,1.8,1.16, -1.8]
    notes = []
    digits = list(pi_digits(1000))
    i = 0 
    indexes = { 4: 0, 8: 0 } 
    for digit in digits:
        if digit == 4:
            #digit = 1
            #notes += explore_part_of_pi(indexes[4], i,digits, beats, tempo)
            indexes[4] = i
        elif digit == 8:
            #digit = 1
            #notes += explore_part_of_pi(indexes[8], i,digits,  beats, tempo)
            indexes[8] = i
        else: 
            notes.append( {
        "note" : digit,
        **show.convert_beat_to_dur_single(beats[i%len(beats)], tempo),
        "chord": 1 
        }
        )
        i +=1 
    return notes

def generate_fraction_song():
    tempo = 105
    #beats =  [1.4, 1.8 ,1.8, 1.16,1.8,-1.16, 1.4, -1.16 , 1.4,1.8,-1.8]*2
    #beats = [1.4, 1.4,1.4,1.4,1.8,1.8,1.8,1.8,1.3 ,1.3, 1.3]*2
    beats = [1.8, 1.8,1.16,1.16,1.8,1.8,1.8,1.8,1.8]
    notes = []
    #digits =  repeating["1/9.4**2"][0].split(".")[1] 
    digits = [ *repeating["1/11**2"][0].split(".")[1]]*4
    #digits = [ *repeating[  "1/3.3**2"][0].split(".")[1]]*4
    # length = int(len(repeating[  "1/9.4**2"][0])/10)
    #digits = [ *repeating[ "1/3.3**2"][0].split(".")[1][1:length]]
    #digits = list(pi_digits(1000))
    
    i = 0 
    indexes = { 4: 0, 8: 0 } 
    for digit in digits:
        #random.shuffle(beats)

        notes.append( {
        "note" : int(digit),
        **show.convert_beat_to_dur_single(beats[i%len(beats)], tempo),
        # "chord": i % 4 +1, 
        # "hold": 1
        }
        )
        i +=1 
    return notes

def shift(seq, n):
    n = n % len(seq)
    return seq[n:] + seq[:n]

def generate_minor_song():
    tempo = 105
    #beats =  [1.4, 1.8 ,1.8, 1.16,1.8,-1.16, 1.4, -1.16 , 1.4,1.8,-1.8]*2
    #beats = [1.4, 1.4,1.4,1.4,1.8,1.8,1.8,1.8,1.3 ,1.3, 1.3]*2
    beats = [1.8, 1.8,1.16,1.16,-1.8,-1.8,1.8,-1.8,-1.8]
    notes = []
    #digits =  repeating["1/9.4**2"][0].split(".")[1] 
    digits = [1,2,3,4,5,6,7,8,-8,-9,-10,-11,-12]*4
    digits = shift(digits, 15)
    digits *= 4
    #digits = [ *repeating[  "1/3.3**2"][0].split(".")[1]]*4
    # length = int(len(repeating[  "1/9.4**2"][0])/10)
    #digits = [ *repeating[ "1/3.3**2"][0].split(".")[1][1:length]]
    #digits = list(pi_digits(1000))
    
    i = 0 
    indexes = { 4: 0, 8: 0 } 
    for digit in digits:
        #random.shuffle(beats)

        notes.append( {
        "note" : int(digit),
        **show.convert_beat_to_dur_single(beats[i%len(beats)], tempo),
         "chord": i % 4 +1, 
         "hold": 0
        }
        )
        i +=1 
    return notes



print(generate_pi_song())

if __name__ == "__main__":
    tempo = 105
    show = ShowTime()
    
    list_data = generate_minor_song() #generate_fraction_song() #  generate_pi_song()
    # show.convert_list_beats_to_durs(list_data, tempo)
    list_data = show.add_read_chords(list_data, 0)  
    note_data = show.convert_to_proper_list(list_data, tempo) 
    print(note_data)    
    # exit()
    format = "%(asctime)s: %(message)s"
    logging.basicConfig(format=format, level=logging.INFO,
                        datefmt="%H:%M:%S")
    logging.info("Main    : before creating thread")
    output_port = mido.get_output_names()[1]
    port = mido.open_output(output_port)
    print(output_port)
    x = threading.Thread(target=show.thread_on, args=(port, note_data,))

    logging.info("Main    : before running thread")
    x.start()

    logging.info("Main    : wait for the thread to finish")
    # x.join()
    logging.info("Main    : all done")
    print("length",len(note_data["commands"]))
    sleep(10)
