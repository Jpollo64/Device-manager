class ParserBase:
    def parse(self, raw: str) -> dict:
        raise NotImplementedError

class ASTMParser(ParserBase):
    def parse(self, raw: str) -> dict:
        lines = raw.splitlines()
        sample_id = None
        results = []
        for l in lines:
            parts = l.split('|')
            if parts[0] == 'P':
                # patient line: sample id at index 2 (may vary)
                sample_id = parts[2] if len(parts) > 2 else None
            if parts[0] == 'R':
                code = parts[2] if len(parts) > 2 else None
                value = parts[3] if len(parts) > 3 else None
                unit = parts[4] if len(parts) > 4 else None
                results.append({'code': code, 'value': value, 'unit': unit})
        return {'sample_id': sample_id, 'results': results, 'raw': raw}

class HL7Parser(ParserBase):
    def parse(self, raw: str) -> dict:
        # Minimal HL7 parser placeholder (expand as needed)
        lines = raw.splitlines()
        sample_id = None
        results = []
        for l in lines:
            parts = l.split('|')
            if parts[0] == 'OBR':
                sample_id = parts[3] if len(parts) > 3 else None
            if parts[0] == 'OBX':
                code = parts[3] if len(parts) > 3 else None
                value = parts[5] if len(parts) > 5 else None
                results.append({'code': code, 'value': value, 'unit': None})
        return {'sample_id': sample_id, 'results': results, 'raw': raw}