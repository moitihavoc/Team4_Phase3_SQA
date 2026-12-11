"""Exercise two connections to the product WebSocket route with controlled send timing."""

import asyncio
import json

from api.app import create_app
from app.modules import module_set
from app.runner import SimRunner
from contracts.runtime import SimCommand
from contracts.ui import SNAPSHOT_WS


class Connection:
    def __init__(self, app):
        self.incoming = asyncio.Queue()
        self.frames = asyncio.Queue()
        self.ready = asyncio.Event()
        self.ready.set()
        self.blocked = asyncio.Event()
        self.incoming.put_nowait({"type": "websocket.connect"})
        scope = {
            "type": "websocket",
            "scheme": "ws",
            "path": SNAPSHOT_WS,
            "query_string": b"",
            "headers": [],
            "subprotocols": [],
        }
        self.task = asyncio.create_task(app(scope, self.incoming.get, self.send))

    async def send(self, message):
        if message["type"] == "websocket.send":
            if not self.ready.is_set():
                self.blocked.set()
            await self.ready.wait()
            self.frames.put_nowait(json.loads(message["text"])["t_sim"])

    def pause(self):
        self.blocked.clear()
        self.ready.clear()

    async def expect(self, time):
        actual = await self.frames.get()
        assert actual == time, f"Expected snapshot at {time} s, received {actual} s"

    async def disconnect(self):
        self.incoming.put_nowait({"type": "websocket.disconnect", "code": 1000})
        await self.task


async def run():
    modules, _ = module_set("real", "real", "real")
    runner = SimRunner(modules, scenario="AT-01", seed=7)
    app = create_app(runner)
    fast, slow = Connection(app), Connection(app)

    async def tick(time):
        runner.tick(1.0)
        await runner.publish()
        await fast.expect(time)

    try:
        await fast.expect(0)
        await slow.expect(0)
        runner.control(SimCommand.START)
        slow.pause()
        await tick(1)
        await slow.blocked.wait()
        await tick(2)
        await tick(3)
        assert slow.frames.empty()
        print("PASS stopped reader: fast received 1, 2, 3 s during a blocked send.")

        slow.ready.set()
        await slow.expect(1)
        await slow.expect(3)
        await tick(4)
        await slow.expect(4)
        print("PASS different speeds: slow received 1 then 3 s; both received 4 s.")

        slow.pause()
        await tick(5)
        await slow.blocked.wait()
        await slow.disconnect()
        assert slow.frames.empty()
        await tick(6)
        print("PASS mid-push disconnect: slow route exited; fast received 6 s.")
        await fast.disconnect()
    finally:
        for client in (slow, fast):
            client.task.cancel()
        await asyncio.gather(slow.task, fast.task, return_exceptions=True)


if __name__ == "__main__":
    asyncio.run(asyncio.wait_for(run(), timeout=10))
