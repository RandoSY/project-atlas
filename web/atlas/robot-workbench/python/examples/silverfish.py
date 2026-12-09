async def main(robot):
    for _ in range(10):
        sample = await robot.read("light")
        difference = sample["Left"] - sample["Right"]
        turn = 12 if difference > 20 else -12 if difference < -20 else 0
        await robot.log({**sample, "turn_degrees": turn})
        if turn:
            await robot.turn(turn)
        else:
            await robot.move(15)
