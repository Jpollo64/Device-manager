import asyncio
from parsers import ASTMParser, HL7Parser
from mapper import Mapper

class Device:
    def __init__(self, cfg: dict):
        self.id = cfg['id']
        self.cfg = cfg
        self.parser = self._choose_parser(cfg.get('protocol', 'ASTM'))
        self.mapper = Mapper(cfg.get('mapping_file'))

    def _choose_parser(self, proto):
        if proto.upper().startswith('ASTM'):
            return ASTMParser()
        if proto.upper().startswith('HL7'):
            return HL7Parser()
        return ASTMParser()

    async def connect(self): raise NotImplementedError
    async def disconnect(self): raise NotImplementedError
    async def read_loop(self, on_raw): raise NotImplementedError

class SerialDevice(Device):
    def __init__(self, cfg):
        super().__init__(cfg)
        self.port = cfg['port']
        self.baud = cfg.get('baudrate', 9600)
        self._ser = None

    async def connect(self):
        import serial
        self._ser = serial.Serial(self.port, self.baud, timeout=1)

    async def disconnect(self):
        if self._ser and self._ser.is_open:
            self._ser.close()

    async def read_loop(self, on_raw):
        loop = asyncio.get_running_loop()
        def blocking_reader():
            try:
                line = self._ser.readline()
                return line.decode(errors='ignore') if line else None
            except Exception:
                return None
        while True:
            raw = await loop.run_in_executor(None, blocking_reader)
            if raw:
                await on_raw(self.id, raw)
            await asyncio.sleep(0.01)

class TCPDevice(Device):
    def __init__(self, cfg):
        super().__init__(cfg)
        self.host = cfg['host']
        self.port = cfg['port']
        self._reader = None
        self._writer = None

    async def connect(self):
        self._reader, self._writer = await asyncio.open_connection(self.host, self.port)

    async def disconnect(self):
        if self._writer:
            self._writer.close()
            await self._writer.wait_closed()

    async def read_loop(self, on_raw):
        while True:
            data = await self._reader.readline()
            if not data:
                await asyncio.sleep(1)
                continue
            raw = data.decode(errors='ignore')
            await on_raw(self.id, raw)