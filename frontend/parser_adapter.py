"""Calls Sawaira's parser if PARSER_TARGET='module:function' is set, otherwise uses a small MOCK parser.
Always returns {"entries": [ {type,item,quantity,unit,amount,customer,needs_followup,followup_question,warnings} ]}"""
import importlib, os, re

FIELDS = ("type", "item", "quantity", "unit", "amount", "customer")
UNITS = {"kilo": "kg", "kg": "kg", "litre": "L", "liter": "L", "packet": "pkt", "dozen": "dozen", "bottle": "bottle"}
NUM_WORDS = {"aik": 1, "ek": 1, "do": 2, "teen": 3, "char": 4, "paanch": 5, "half": 0.5, "aadha": 0.5}
ALIAS = {"chaawal": "chawal", "chini": "cheeni", "cheni": "cheeni", "aata": "atta", "tel": "cooking oil", "oil": "cooking oil"}
HONORIFICS = {"bhai", "baji", "khala", "mrs", "mr", "sahab"}
SELL = ("beche", "becha", "bechi", "bika", "bik", "beda")
BUY = ("mangwai", "mangwaya", "mangwaye", "kharida", "kharidi", "kharide")
EXPENSE = {"bijli": "bijli", "kiraya": "kiraya", "gas": "gas", "pani": "pani", "internet": "internet",
           "tankhwah": "tankhwah", "mazdoor": "mazdoor", "load": "mobile load", "safai": "safai"}

def _blank(t="unknown"):
    return {"type": t, "item": None, "quantity": None, "unit": None, "amount": None, "customer": None,
            "needs_followup": False, "followup_question": None, "warnings": []}

def _mock_one(text):
    t = text.lower().replace(",", "")
    w = t.split()
    e = _blank()
    nums = [float(x) for x in re.findall(r"\d+(?:\.\d+)?", t)]
    if any(x in w for x in ("wapas", "ada")) or "de diye" in t or "diye" in w and "ne" in w:
        e["type"] = "udhaar_wapsi"
    elif "udhaar" in w or "udhaar" in t:
        e["type"] = "udhaar"
    elif any(x in w for x in BUY):
        e["type"] = "kharidari"
    elif any(x in w for x in SELL):
        e["type"] = "sale"
    elif any(k in w for k in EXPENSE):
        e["type"] = "kharcha"
    else:
        return e
    # customer
    if e["type"] in ("udhaar", "udhaar_wapsi"):
        m = re.match(r"((?:mrs\s+)?[A-Za-z]+)(?:\s+(?:bhai|baji|khala))?\s+(ko|ne)\b", text.strip(), re.I)
        if m:
            e["customer"] = m.group(1).title()
    # unit + quantity + item
    for i, tok in enumerate(w):
        if tok in UNITS:
            e["unit"] = UNITS[tok]
            prev = w[i - 1] if i else ""
            if prev in NUM_WORDS: e["quantity"] = NUM_WORDS[prev]
            elif re.fullmatch(r"\d+(\.\d+)?", prev): e["quantity"] = float(prev)
            item = []
            for x in w[i + 1:]:
                if re.fullmatch(r"\d+", x) or x in SELL + BUY + ("udhaar", "mein", "ki", "ka", "ke"): break
                item.append(ALIAS.get(x, x))
            e["item"] = " ".join(item) or None
            break
    if e["type"] == "kharcha":
        e["item"] = next((v for k, v in EXPENSE.items() if k in w), None)
    # amount = the number that is not the quantity
    rest = [n for n in nums if n != e["quantity"]]
    e["amount"] = rest[-1] if rest else None
    # follow-up instead of guessing
    if e["type"] in ("sale", "kharidari", "kharcha", "udhaar", "udhaar_wapsi") and e["amount"] is None:
        e["needs_followup"] = True
        e["followup_question"] = "Kitne rupay ki? (What was the amount?)"
    elif e["type"] in ("udhaar", "udhaar_wapsi") and not e["customer"]:
        e["needs_followup"] = True
        e["followup_question"] = "Kis customer ka? (Which customer?)"
    return e

def mock_parse(text):
    parts = re.split(r"\s+aur\s+", text.strip())
    return {"entries": [_mock_one(p) for p in parts if p], "raw_text": text}

def parse(text):
    target = os.environ.get("PARSER_TARGET")
    if not target:
        return mock_parse(text)
    mod, fn = target.split(":")
    out = getattr(importlib.import_module(mod), fn)(text)
    if isinstance(out, dict) and "entries" in out:
        return out
    if out is None:
        return {"entries": [_blank()], "raw_text": text}
    return {"entries": out if isinstance(out, list) else [out], "raw_text": text}
