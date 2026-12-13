#!/usr/bin/python3

from importlib import util
import asyncio
from nio import (AsyncClient, SyncResponse, RoomMessageText)


async_client = AsyncClient("http://10.8.0.4:8008", "bot")

#response = await async_client.login("Prrt11253")
#print(response)
async def main():
    response = await async_client.login("qwertyuioplkjhgfdsa#@!")
    print(response)
    while (True):
        sync_response = await async_client.sync(30000)
        print(sync_response)

        if len(sync_response.rooms.join) > 0:
            joins = sync_response.rooms.join
            for room_id in joins:
                for event in joins[room_id].timeline.events:
                    print(event)


        response_string = "!replybot"

        if len(sync_response.rooms.join) > 0:
            joins = sync_response.rooms.join
            for room_id in joins:
                for event in joins[room_id].timeline.events:
                    if hasattr(event, 'body') and event.body.startswith(response_string):
                        print(event)

        joins = sync_response.rooms.join
        for room_id in joins:
            for event in joins[room_id].timeline.events:
                if hasattr(event, 'body') and event.body.startswith(response_string):
                    response_body = event.body.replace(response_string, "").strip()
                    content = {
                        "body": response_body,
                        "msgtype": "m.text"
                    }
                    await async_client.room_send(room_id, 'm.room.message', content)


loop = asyncio.get_event_loop()
loop.run_until_complete(main())
