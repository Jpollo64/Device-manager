import asyncio, logging, json
from device_manager import DeviceManager

logging.basicConfig(level=logging.INFO)

async def main():
    dm = DeviceManager("config.json")
    await dm.start()
    # run forever (Ctrl+C to stop)
    try:
        while True:
            await asyncio.sleep(3600)
    except KeyboardInterrupt:
        await dm.stop()

if __name__ == "__main__":
    asyncio.run(main())