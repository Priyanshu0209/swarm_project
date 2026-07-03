import asyncio

HELP = """
╔══════════════════════════════════════════╗
║     3-DRONE SWARM COMMAND CONSOLE       ║
╠══════════════════════════════════════════╣
║  t        — Takeoff all                 ║
║  l        — Land all                    ║
║  h        — Hover                       ║
║  r        — Return to Launch            ║
║  estop    — Emergency Stop              ║
║  w/s      — Forward / Backward          ║
║  a/d      — Left / Right                ║
║  q/e      — Rotate Left / Right         ║
║  up/dn    — Altitude Up / Down          ║
║  +/-      — Speed Up / Down             ║
║  1        — Diamond formation           ║
║  2        — V formation                 ║
║  3        — Line formation              ║
║  4        — Square formation            ║
║  5        — Circle formation            ║
║  p        — Pause mission               ║
║  c        — Continue mission            ║
║  status   — Show swarm status           ║
║  help     — Show this menu              ║
║  x        — Exit                        ║
╚══════════════════════════════════════════╝
"""

class SwarmConsole:
    def __init__(self, swarm):
        self.swarm = swarm

    async def start(self):
        print(HELP)
        while True:
            try:
                cmd = await asyncio.to_thread(input, "swarm> ")
                cmd = cmd.strip().lower()
                await self._handle(cmd)
            except (EOFError, KeyboardInterrupt):
                break
            except Exception as e:
                print(f"[ERR] {e}")

    async def _handle(self, cmd):
        l = self.swarm.leader
        s = self.swarm

        if cmd == "t":
            if s.is_flying:
                print("[!!] Already flying")
                return
            print("[..] Takeoff sequence starting...")
            await s.takeoff()
            print("[OK] Swarm airborne")

        elif cmd == "l":
            print("[..] Landing all drones...")
            await s.land()
            print("[OK] All drones landing")

        elif cmd == "h":
            if l: l.hover(); print("[OK] Hover")

        elif cmd == "r":
            print("[..] Return to Launch...")
            await s.return_to_launch()
            print("[OK] RTL commanded")

        elif cmd == "estop":
            print("[!!] EMERGENCY STOP")
            await s.emergency_stop()
            print("[OK] All motors killed")

        elif cmd == "w":
            if l and l.in_offboard: l.move_forward();  print("[OK] Forward")
        elif cmd == "s":
            if l and l.in_offboard: l.move_backward(); print("[OK] Backward")
        elif cmd == "a":
            if l and l.in_offboard: l.move_left();     print("[OK] Left")
        elif cmd == "d":
            if l and l.in_offboard: l.move_right();    print("[OK] Right")
        elif cmd == "q":
            if l and l.in_offboard: l.rotate_left();   print("[OK] Rotate Left")
        elif cmd == "e":
            if l and l.in_offboard: l.rotate_right();  print("[OK] Rotate Right")
        elif cmd == "up":
            if l and l.in_offboard: l.move_up();       print("[OK] Altitude Up")
        elif cmd == "dn":
            if l and l.in_offboard: l.move_down();     print("[OK] Altitude Down")
        elif cmd == "h":
            if l: l.stop_move(); print("[OK] Stop")

        elif cmd == "+":
            if l: l.increase_speed()
        elif cmd == "-":
            if l: l.decrease_speed()

        elif cmd == "p":
            s.pause_mission()
            print("[OK] Paused")

        elif cmd == "c":
            s.continue_mission()
            print("[OK] Continued")

        elif cmd in ("1","2","3","4","5"):
            names = {"1":"diamond","2":"v","3":"line","4":"square","5":"circle"}
            s.set_formation(names[cmd])
            print(f"[OK] Formation: {names[cmd].upper()}")

        elif cmd == "status":
            self._status()

        elif cmd in ("help","?"):
            print(HELP)

        elif cmd == "x":
            print("[OK] Exiting...")
            s.cleanup()
            import sys; sys.exit(0)

        elif cmd == "":
            pass
        else:
            print(f"[??] Unknown: '{cmd}' — type 'help'")

    def _status(self):
        s = self.swarm
        l = s.leader
        print(f"\n{'='*44}")
        print(f"  Flying    : {'YES' if s.is_flying else 'NO'}")
        print(f"  Paused    : {'YES' if s.mission_paused else 'NO'}")
        print(f"  Formation : {s.formation.get_name()}")
        if l:
            print(f"  Speed     : {l.speed:.1f} m/s")
            print(f"  Offboard  : {'YES' if l.in_offboard else 'NO'}")
            print(f"  Yaw       : {l.yaw:.1f}°")
        print(f"  Leader N  : {s._leader_north:.2f}m")
        print(f"  Leader E  : {s._leader_east:.2f}m")
        print(f"  Leader Alt: {s._leader_alt:.2f}m")
        for f in s.followers:
            print(f"  {f.name}     : N={f.target_north:.2f} E={f.target_east:.2f} Alt={f.target_alt:.2f}")
        print(f"{'='*44}\n")
