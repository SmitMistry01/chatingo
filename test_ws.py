import asyncio
import json
import websockets

async def send_message():
    uri = "ws://127.0.0.1:8000/ws/chat/20/"
    try:
        async with websockets.connect(uri) as ws:
            payload = {'message': 'hii from test script', 'username': 'smit', 'room_id': 20}
            await ws.send(json.dumps(payload))
            try:
                resp = await asyncio.wait_for(ws.recv(), timeout=3.0)
                print('Received:', resp)
            except asyncio.TimeoutError:
                print('No response received within timeout')
    except Exception as e:
        print('Connection failed:', repr(e))

if __name__ == '__main__':
    asyncio.run(send_message())
