import asyncio, json, logging
from typing import Dict
from queue_db import QueueDB
from api_client import APIClient
from devices import SerialDevice, TCPDevice

logger = logging.getLogger("DeviceManager")

class DeviceManager:
    def __init__(self, config_path: str):
        with open(config_path) as f:
            self.config = json.load(f)
        self.devices: Dict[str, object] = {}
        self.queue = QueueDB(self.config.get("queue_db", "queue.db"))
        self.api = APIClient(self.config["lims"])
        self._running = False

    async def start(self):
        self._running = True
        for dcfg in self.config.get("devices", []):
            dev = self.register_device(dcfg)
            await dev.connect()
            asyncio.create_task(dev.read_loop(self.on_message))
        asyncio.create_task(self._queue_worker())
        logger.info("DeviceManager started")

    def register_device(self, dcfg: dict):
        dtype = dcfg.get("type", "serial")
        if dtype == "serial":
            dev = SerialDevice(dcfg)
        else:
            dev = TCPDevice(dcfg)
        self.devices[dcfg["id"]] = dev
        return dev

    async def on_message(self, device_id: str, raw: str):
        device = self.devices.get(device_id)
        try:
            parsed = device.parser.parse(raw)
            mapped = device.mapper.map(parsed)
            resp = await self.api.post_result(mapped)
            if resp.ok:
                logger.info(f"Sent result for {parsed.get('sample_id')} from {device_id}")
            else:
                logger.warning("API returned not-ok, queueing")
                self.queue.push(device_id, mapped, raw)
        except Exception as e:
            logger.exception("Error processing message, queueing raw")
            self.queue.push(device_id, {"raw": raw}, raw)

    async def _queue_worker(self):
        while self._running:
            rows = self.queue.pop(limit=20)
            for row in rows:
                try:
                    resp = await self.api.post_result(row['payload'])
                    if resp.ok:
                        self.queue.mark_success(row['id'])
                    else:
                        self.queue.increment_attempt(row['id'])
                except Exception:
                    logger.exception("Queue worker error")
                    self.queue.increment_attempt(row['id'])
            await asyncio.sleep(5)

    async def stop(self):
        self._running = False
        for dev in self.devices.values():
            await dev.disconnect()
        logger.info("DeviceManager stopped")