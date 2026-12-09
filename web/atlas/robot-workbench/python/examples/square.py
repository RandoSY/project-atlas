async def main(robot):
    await robot.pen(True)
    try:
        for side in range(4):
            await robot.move(100)
            await robot.turn(90)
            await robot.log({"side_completed": side + 1, "command_mm": 100})
    finally:
        await robot.pen(False)
