import asyncio
import subprocess
import os
from mavsdk import System
from config import SWARM_CONFIG, MAVSDK_SERVER

GRPC_BASE = 50060
_procs = []

async def connect_all_drones() -> dict:
    cfg = SWARM_CONFIG
    all_cfgs = [cfg["leader"]] + cfg["followers"]

    # Kill any old servers first
    for i, c in enumerate(all_cfgs):
        grpc = GRPC_BASE + i
        port = c["port"]
        cmd = [MAVSDK_SERVER, "-p", str(grpc), f"udpin://0.0.0.0:{port}"]
        print(f"[Server] {c['name']} grpc={grpc} udpin={port}")
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )
        _procs.append(proc)

    await asyncio.sleep(4)

    systems = {}
    for i, c in enumerate(all_cfgs):
        name = c["name"]
        grpc = GRPC_BASE + i
        print(f"[Connect] {name}...")
        system = System(mavsdk_server_address="localhost", port=grpc)
        await system.connect()
        connected = False
        for _ in range(20):
            async for state in system.core.connection_state():
                connected = state.is_connected
                break
            if connected:
                break
            await asyncio.sleep(0.5)
        if not connected:
            print(f"[Connect] {name} FAILED — check PX4")
        else:
            print(f"[Connect] {name} OK!")
        systems[name] = system

    return systems

def kill_servers():
    for p in _procs:
        try: p.terminate()
        except: pass
