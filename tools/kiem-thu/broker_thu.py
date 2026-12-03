import asyncio
from amqtt.broker import Broker
cfg = {'listeners': {'default': {'type': 'tcp', 'bind': '127.0.0.1:1883'}, 'ws': {'type': 'ws', 'bind': '127.0.0.1:8090'}},
       'sys_interval': 0, 'auth': {'allow-anonymous': True, 'plugins': ['auth_anonymous']}, 'topic-check': {'enabled': False}}
async def main():
    b = Broker(cfg); await b.start(); print('broker up', flush=True); await asyncio.Event().wait()
asyncio.run(main())
