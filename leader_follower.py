import asyncio
from mavsdk import System
from mavsdk.offboard import PositionNedYaw

# MAVSDK Ports
LEADER_PORT = 14660
F1_PORT = 14661
F2_PORT = 14662
F3_PORT = 14663
F4_PORT = 14664

# Formation Offsets (North, East)
OFFSETS = {
    "F1": (-2.0,  2.0),
    "F2": (-2.0, -2.0),
    "F3": (-4.0,  2.0),
    "F4": (-4.0, -2.0)
}

leader_north = 0.0
leader_east = 0.0
leader_down = -5.0


async def connect_drone(port, name):
    drone = System()

    await drone.connect(
        system_address=f"udpin://0.0.0.0:{port}"
    )

    async for state in drone.core.connection_state():
        if state.is_connected:
            print(f"{name} Connected")
            break

    return drone


async def track_leader(leader):
    global leader_north
    global leader_east
    global leader_down

    async for pos in leader.telemetry.position_velocity_ned():

        leader_north = pos.position.north_m
        leader_east = pos.position.east_m
        leader_down = pos.position.down_m


async def control_follower(drone, offset_n, offset_e, name):

    await drone.offboard.set_position_ned(
        PositionNedYaw(
            0.0,
            0.0,
            -5.0,
            0.0
        )
    )

    try:
        await drone.offboard.start()
        print(f"{name} Offboard Started")
    except Exception as e:
        print(name, e)
        return

    while True:

        target_n = leader_north + offset_n
        target_e = leader_east + offset_e
        target_d = leader_down

        await drone.offboard.set_position_ned(
            PositionNedYaw(
                target_n,
                target_e,
                target_d,
                0.0
            )
        )

        await asyncio.sleep(0.05)


async def main():

    leader = await connect_drone(
        LEADER_PORT,
        "Leader"
    )

    f1 = await connect_drone(
        F1_PORT,
        "Follower1"
    )

    f2 = await connect_drone(
        F2_PORT,
        "Follower2"
    )

    f3 = await connect_drone(
        F3_PORT,
        "Follower3"
    )

    f4 = await connect_drone(
        F4_PORT,
        "Follower4"
    )

    print("All Drones Connected")

    await asyncio.gather(

        track_leader(leader),

        control_follower(
            f1,
            OFFSETS["F1"][0],
            OFFSETS["F1"][1],
            "F1"
        ),

        control_follower(
            f2,
            OFFSETS["F2"][0],
            OFFSETS["F2"][1],
            "F2"
        ),

        control_follower(
            f3,
            OFFSETS["F3"][0],
            OFFSETS["F3"][1],
            "F3"
        ),

        control_follower(
            f4,
            OFFSETS["F4"][0],
            OFFSETS["F4"][1],
            "F4"
        )

    )


if __name__ == "__main__":
    asyncio.run(main())
