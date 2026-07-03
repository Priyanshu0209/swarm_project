import asyncio
import os
from config import DASHBOARD_HZ

CLEAR="\033[2J\033[H"
BOLD="\033[1m"; GREEN="\033[92m"; RED="\033[91m"
YELLOW="\033[93m"; CYAN="\033[96m"; DIM="\033[2m"; RESET="\033[0m"

def _bar(pct,w=8):
    f=int(pct/100*w)
    return GREEN+"█"*f+DIM+"░"*(w-f)+RESET

def _conn(ok): return GREEN+"●"+RESET if ok else RED+"●"+RESET
def _armed(a): return YELLOW+"ARMED"+RESET if a else DIM+"DISARM"+RESET

class Dashboard:
    def __init__(self,telem,swarm,formation):
        self.telem=telem; self.swarm=swarm; self.formation=formation
        self._task=None

    async def start(self):
        self._task=asyncio.create_task(self._loop())

    async def _loop(self):
        while True:
            await asyncio.sleep(1.0/DASHBOARD_HZ)
            self._render()

    def _render(self):
        l=self.swarm.leader
        lines=[]
        lines.append(BOLD+CYAN+"="*60+RESET)
        lines.append(BOLD+CYAN+"        DRONE SWARM COMMAND CENTER"+RESET)
        lines.append(BOLD+CYAN+"="*60+RESET)
        fly=GREEN+"FLYING"+RESET if self.swarm.is_flying else DIM+"GROUNDED"+RESET
        pau=(YELLOW+" [PAUSED]"+RESET) if self.swarm.mission_paused else ""
        lines.append(f"  Formation: {BOLD}{self.formation.get_name():<12}{RESET} Speed: {BOLD}{l.speed:.1f}m/s{RESET}  {fly}{pau}")
        lines.append("")
        lines.append(f"  {'DRONE':<8} {'CON':>3} {'ARM':>6} {'ALT':>6} {'SPD':>5} {'HDG':>5} {'MODE':<12} BAT")
        lines.append("  "+"-"*56)
        for name,s in self.telem.all().items():
            spd=(s.vx**2+s.vy**2)**0.5
            lines.append(
                f"  {name:<8} {_conn(s.connected):>3} {_armed(s.armed):>6} "
                f"{s.rel_alt:>5.1f}m {spd:>4.1f} {s.heading:>4.0f}° "
                f"{s.flight_mode:<12} {_bar(s.battery_pct)}{s.battery_pct:>3.0f}%"
            )
        lines.append("")
        lines.append("  T=Takeoff L=Land H=Hover R=RTL ESC=ESTOP")
        lines.append("  W/S=Fwd/Bk  A/D=Left/Right  Q/E=Yaw  UP/DN=Alt")
        lines.append("  1-5=Formation  8=Expand  9=Contract  0=Rotate")
        lines.append(BOLD+CYAN+"="*60+RESET)
        os.write(1,(CLEAR+"\n".join(lines)+"\n").encode())

    def stop(self):
        if self._task: self._task.cancel()
