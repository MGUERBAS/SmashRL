from emulator.input_sender import InputSender, BUTTON
import numpy as np, time

sender = InputSender()
sender.connect()
input("Lance Ryujinx, sélectionne 'SmashRL Virtual Gamepad' en Joueur 1, entre en match, puis [Entrée]")
for _ in range(120):
    sender.send_action(BUTTON["NONE"], np.array([1.0, 0.0]))
    time.sleep(1/60)
sender.release_all()