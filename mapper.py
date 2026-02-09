import json
import os

class Mapper:
    def __init__(self, mapping_file: str = None):
        self.map = {}
        if mapping_file and os.path.exists(mapping_file):
            with open(mapping_file) as f:
                self.map = json.load(f)

    def map(self, parsed: dict) -> dict:
        results_mapped = []
        for r in parsed.get('results', []):
            code = r.get('code')
            lims_code = self.map.get(code, code)
            results_mapped.append({'parameter': lims_code, 'value': r.get('value'), 'unit': r.get('unit')})
        return {'sample_id': parsed.get('sample_id'), 'results': results_mapped, 'raw': parsed.get('raw')}