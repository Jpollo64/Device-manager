import aiohttp, asyncio

class APIClient:
    def __init__(self, cfg):
        self.base = cfg.get('base_url')
        self.token = cfg.get('token')
        self.timeout = cfg.get('timeout', 5)

    async def post_result(self, payload):
        headers = {'Authorization': f'Bearer {self.token}', 'Content-Type': 'application/json'}
        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(f"{self.base}/api/v1/results", json=payload, headers=headers, timeout=self.timeout) as resp:
                    text = await resp.text()
                    return type('Resp', (), {'ok': resp.status in (200,201), 'status': resp.status, 'text': text})
            except asyncio.TimeoutError:
                return type('Resp', (), {'ok': False, 'status': 504, 'text': 'timeout'})
            except Exception as e:
                return type('Resp', (), {'ok': False, 'status': 500, 'text': str(e)})