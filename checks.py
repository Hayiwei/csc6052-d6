import re

BULLET = r"[-*+•]"
NUMBER = r"(\d+)[.)]"
MARKER = re.compile(rf"^(?:{BULLET}|{NUMBER})\s+")
WORD = re.compile(r"[^\W_]+(?:[-'’][^\W_]+)*", re.UNICODE)

def inspect(text, target_format, bounds):
    lines=[s.strip() for s in text.strip().splitlines() if s.strip()]
    n=sum(len(WORD.findall(MARKER.sub("", s))) for s in lines)
    if target_format=="bullets":
        fmt=len(lines)>=2 and all(re.fullmatch(BULLET+r"\s+\S.*",s) for s in lines)
    elif target_format=="numbered":
        matches=[re.fullmatch(NUMBER+r"\s+\S.*",s) for s in lines]
        fmt=len(lines)>=2 and all(matches) and [int(m[1]) for m in matches]==list(range(1,len(lines)+1))
    elif target_format=="paragraph":
        fmt=bool(lines) and not re.search(r"\n\s*\n",text.strip()) and not any(MARKER.match(s) or s.startswith(("#", "```")) for s in lines)
    else:
        raise ValueError(target_format)
    return {"words":n,"length":int(bounds[0]<=n<=bounds[1]),"format":int(fmt)}

def objective(task,text):
    all_attrs={**task["invariants"],**task["targets"]}
    return inspect(text,all_attrs["format"],all_attrs["length"])
