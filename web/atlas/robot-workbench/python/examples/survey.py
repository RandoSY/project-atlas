async def main(robot):
    for sensor in ("light", "accel", "battery"):
        await robot.log({"sensor": sensor, **await robot.read(sensor)})
