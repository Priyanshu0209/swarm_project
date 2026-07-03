import asyncio
from pynput import keyboard

FORMATION_KEYS={
    '1':'diamond','2':'v','3':'line','4':'square','5':'circle',
    '6':'arrow','7':'pentagon','8':'expand','9':'contract','0':'rotate',
}

class KeyboardController:
    def __init__(self,swarm):
        self.swarm=swarm; self._held=set()
        self._listener=None; self._task=None

    def start(self):
        self._listener=keyboard.Listener(
            on_press=self._on_press,on_release=self._on_release)
        self._listener.start()
        self._task=asyncio.get_event_loop().create_task(self._held_loop())
        print("[Keyboard] Active — press T to takeoff!")

    def _on_press(self,key):
        print(f"KEY PRESSED: {key}")
        try:
            c=key.char.lower() if hasattr(key,'char') and key.char else None
        except AttributeError:
            c=None
        if c=='t': asyncio.get_event_loop().create_task(self.swarm.takeoff())
        elif c=='l': asyncio.get_event_loop().create_task(self.swarm.land())
        elif c=='h': self.swarm.leader.hover()
        elif c=='r': asyncio.get_event_loop().create_task(self.swarm.return_to_launch())
        elif c=='p': self.swarm.pause_mission()
        elif c in('c','x'): self.swarm.continue_mission()
        elif c in('+','='): self.swarm.leader.increase_speed()
        elif c=='-': self.swarm.leader.decrease_speed()
        elif c in FORMATION_KEYS: self.swarm.set_formation(FORMATION_KEYS[c])
        elif key==keyboard.Key.esc:
            asyncio.get_event_loop().create_task(self.swarm.emergency_stop())
        if c in('w','s','a','d','q','e'): self._held.add(c)
        if key in(keyboard.Key.up,keyboard.Key.down,
                  keyboard.Key.left,keyboard.Key.right): self._held.add(key)

    def _on_release(self,key):
        try:
            c=key.char.lower() if hasattr(key,'char') and key.char else None
        except AttributeError:
            c=None
        if c in self._held:
            self._held.discard(c)
            if c in('w','s'): self.swarm.leader.vx=0.0
            if c in('a','d'): self.swarm.leader.vy=0.0
        if key in self._held:
            self._held.discard(key)
            if key in(keyboard.Key.up,keyboard.Key.down): self.swarm.leader.vz=0.0
            if key in(keyboard.Key.left,keyboard.Key.right): self.swarm.leader.vy=0.0

    async def _held_loop(self):
        while True:
            l=self.swarm.leader
            if l.in_offboard:
                if 'w' in self._held: l.move_forward()
                if 's' in self._held: l.move_backward()
                if 'a' in self._held: l.move_left()
                if 'd' in self._held: l.move_right()
                if 'q' in self._held: l.rotate_left()
                if 'e' in self._held: l.rotate_right()
                if keyboard.Key.up in self._held:    l.move_up()
                if keyboard.Key.down in self._held:  l.move_down()
                if keyboard.Key.left in self._held:  l.drift_left()
                if keyboard.Key.right in self._held: l.drift_right()
            await asyncio.sleep(0.05)

    def stop(self):
        if self._listener: self._listener.stop()
        if self._task: self._task.cancel()
