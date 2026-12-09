async def main(robot):
    """Record a baseline with the robot stationary on a level surface."""
    for _ in range(20):
        sample = await robot.read("accel")
        await robot.log(sample)
        await robot.wait(100)
