from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from api.utility.webSocket import ConnectionManager

websocket_route = APIRouter()

manager = ConnectionManager()


@websocket_route.websocket("/chat")
async def chat_websocket(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            await manager.send_message(f"Client says: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        await manager.send_message("A client has disconnected.")
