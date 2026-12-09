async def main(robot):
    for trial in range(1, 4):
        await robot.drive(30, 30, 600)
        await robot.log({"trial": trial, "demand_percent": 30, "command_ms": 600})
        await robot.wait(1000)
