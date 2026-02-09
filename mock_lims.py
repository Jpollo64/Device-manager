from aiohttp import web
import asyncio, json

async def handle_results(request):
    data = await request.json()
    print('Received payload:', json.dumps(data))
    # simple validation
    if 'sample_id' in data:
        return web.json_response({'status': 'accepted'}, status=201)
    return web.json_response({'error': 'invalid'}, status=400)

app = web.Application()
app.router.add_post('/api/v1/results', handle_results)

if __name__ == '__main__':
    web.run_app(app, host='127.0.0.1', port=8000)