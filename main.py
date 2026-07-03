import asyncio, signal, sys
from swarm_manager import SwarmManager
from swarm_console import SwarmConsole

async def main():
    print("\n" + "="*44)
    print("  PX4 3-DRONE SWARM CONTROL SYSTEM")
    print("="*44 + "\n")

    swarm = SwarmManager()
    print("[Boot] Connecting drones...")
    await swarm.connect_all()
    print("[Boot] Ready!\n")

    console = SwarmConsole(swarm)

    loop = asyncio.get_running_loop()
    def _shutdown(sig, frame):
        print("\n[Swarm] Shutting down...")
        swarm.cleanup()
        sys.exit(0)
    signal.signal(signal.SIGINT,  _shutdown)
    signal.signal(signal.SIGTERM, _shutdown)

    await console.start()

if __name__ == "__main__":
    asyncio.run(main())
