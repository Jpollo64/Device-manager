# BIONEXUS Device Manager - Project Skeleton

Minimal project skeleton for a Device Driver style middleware that connects laboratory analyzers to BIONEXUS LIMS.

## Structure
- `main.py` - orchestrator (DeviceManager)
- `devices.py` - device base classes (SerialDevice, TCPDevice)
- `parsers.py` - simple ASTM/HL7/CSV parsers
- `mapper.py` - mapping engine (device codes -> LIMS codes)
- `queue_db.py` - SQLite queue/persistence
- `api_client.py` - async HTTP client to post results to LIMS
- `config.json` - example configuration
- `mappings/` - mapping JSON files per device
- `docker-compose.yml` - simple deployment hint
- `requirements.txt` - Python dependencies
- `mock_lims.py` - lightweight mock LIMS server for testing

## Quick start (local)
1. Create a Python venv: `python -m venv venv && source venv/bin/activate`
2. Install deps: `pip install -r requirements.txt`
3. Edit `config.json` to match your environment.
4. Run mock LIMS for testing: `python mock_lims.py`
5. Run DeviceManager (development): `python main.py`

## Notes
- This is a skeleton for development and testing only.
- For production: containerize, use systemd, secure network (VLAN/TLS), and add monitoring.