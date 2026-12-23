"""Fail closed on common sensitive-data patterns; private source approval remains required."""
import json, re
from pathlib import Path
from board import validate
ROOT=Path(__file__).resolve().parent
PATTERNS=[
    r'https?://', r'[\w.+-]+@[\w.-]+\.[a-z]{2,}', r'(?:\+?86\s*)?1[3-9]\d{9}', 
    r'\b(?:sk-|ghp_|github_pat_)[A-Za-z0-9_-]{15,}', r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
    r'薪资|薪酬|年薪|月薪|保密|内部JD|候选人姓名|身份证|手机号',
    r'\b(?:salary|compensation package|confidential client|passport number|private key|api key)\b',
    r'\bS\$\s*\d+|\bUSD\s*\d+|人民币\s*\d+',
]
def main():
    rows=validate(json.loads((ROOT/'jobs.json').read_text(encoding='utf-8')))
    for row in rows:
        for key in ('title','base','focus'):
            if any(re.search(p,row[key],re.IGNORECASE) for p in PATTERNS):
                raise SystemExit('Sensitive-looking text detected in public job fields; use the private management table and review the anonymous wording.')
    translations=json.loads((ROOT/'translations.json').read_text(encoding='utf-8'))
    for k, t in translations.items():
        if not isinstance(t,dict) or set(t)!={'en','zh'}: raise SystemExit('Invalid translation entry')
        if any(not isinstance(v,str) or any(re.search(p,v,re.IGNORECASE) for p in PATTERNS) for v in [k,*t.values()]):
            raise SystemExit('Sensitive-looking content in translation entry; review privately.')
if __name__=='__main__': main()
