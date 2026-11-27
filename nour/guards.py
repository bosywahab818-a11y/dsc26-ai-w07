"""PII detection and redaction for Egyptian pharmacist notes."""
from __future__ import annotations
import calendar,re
_TRANS=str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹","01234567890123456789")
_ID=re.compile(r"(?<![0-9])[23][0-9]{12}(?![0-9])")
_PHONE=re.compile(r"(?<![0-9+])(?:(?:\+[ -]*2|0[ -]*0[ -]*2|2)[ -]*)?0[ -]*1[ -]*[0125](?:[ -]*[0-9]){8}(?![0-9])")
_GOV={f"{n:02d}" for n in (*range(1,5),*range(11,20),*range(21,30),*range(31,36))}|{"88"}
def _valid_id(s):
    if len(s)!=14 or s[0] not in "23": return False
    year=(1900 if s[0]=="2" else 2000)+int(s[1:3]); month=int(s[3:5]); day=int(s[5:7])
    return 1<=month<=12 and 1<=day<=calendar.monthrange(year,month)[1] and s[7:9] in _GOV
def find_pii(text: str) -> list[dict]:
    norm=text.translate(_TRANS); found=[]; ids=[]
    for m in _ID.finditer(norm):
        if _valid_id(m.group()):
            a,b=m.span(); found.append({"type":"NATIONAL_ID","start":a,"end":b}); ids.append((a,b))
    for m in _PHONE.finditer(norm):
        a,b=m.span()
        if not any(a<y and b>x for x,y in ids):
            found.append({"type":"PHONE","start":a,"end":b})
    return sorted(found,key=lambda x:(x["start"],x["end"]))
def redact(text: str) -> tuple[str,list[dict]]:
    matches=find_pii(text)
    if not matches: return text,matches
    out=[]; pos=0
    for m in matches:
        out.extend((text[pos:m["start"]],f'[{m["type"]}]')); pos=m["end"]
    out.append(text[pos:])
    return "".join(out),matches
