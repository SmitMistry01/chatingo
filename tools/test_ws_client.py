import asyncio
import websockets

async def main():
    uri = "ws://127.0.0.1:8000/ws/chat/20/"
    try:
        async with websockets.connect(uri) as ws:
            print("Connected to", uri)
            await ws.send('{"message":"hello","username":"test","room_id":"20"}')
            print("Sent test message")
            # wait a bit to receive any broadcast
            try:
                msg = await asyncio.wait_for(ws.recv(), timeout=2)
                print("Received:", msg)
            except asyncio.TimeoutError:
                print("No message received (timeout)")
    except Exception as e:
        print("Connection error:", repr(e))

if __name__ == '__main__':
    asyncio.run(main())
