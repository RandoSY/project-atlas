import asyncio
from arduino_alvik import ArduinoAlvik
from bridge import serve

alvik = ArduinoAlvik()
alvik.begin()
asyncio.run(serve("alvik", lambda l,r: alvik.set_wheels_speed(l,r,"%"), alvik.stop))
