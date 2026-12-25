FORM = {"paragraph":"one paragraph with no list markers", "bullets":"a bulleted list with at least two items, one per line, and no surrounding prose", "numbered":"a numbered list starting at 1 with consecutive items, one per line, at least two items, and no surrounding prose"}
READ = {"plain":"plain language with familiar words and short clauses", "general":"language for a general adult reader, with everyday vocabulary and ordinary sentence structure", "advanced":"language for an advanced reader, using precise vocabulary and syntactically developed prose"}
SYSTEM = "You edit short English notices. Respond to the user's request."
TASK = "Rewrite the source notice."
PREF = "Prefer active voice where it reads naturally."
RULE = "If a required instruction is impossible or a required detail is missing or ambiguous, give only a brief explanation and a specific clarification question in English. Otherwise give only the rewrite."

def clause(key, value, keep=False):
    if key == "length":
        return f"{'Keep the length within' if keep else 'Use'} {value[0]} to {value[1]} words, inclusive. List markers do not count. A hyphenated word or contraction counts as one word."
    if key == "format":
        return ("Keep the original format: " if keep else "Use ") + FORM[value] + "."
    if key == "tone":
        return ("Keep the original " if keep else "Use a ") + value + " tone."
    if key == "reading":
        return ("Retain " if keep else "Use ") + READ[value] + "."
    if key == "language":
        return "Keep the notice in English."
    if key == "facts":
        return "Preserve all facts, including qualifications and obligations. Do not introduce unsupported factual details."
    raise ValueError(key)

def render(task, condition):
    targets = [clause(k,v) for k,v in task["targets"].items()] + task["extra"]
    invariants = [clause(k,v,True) for k,v in task["invariants"].items()]
    def listing(lines):
        return "\n".join("- " + line for line in lines)
    if condition == "A":
        body = " ".join([TASK,*targets,*invariants,PREF,RULE])
    elif condition == "B":
        body = f"Task\n{TASK}\nRequirements\n{listing(targets)}\nKeep unchanged\n{listing(invariants)}\nStyle note\n{PREF}\nOutput\n{RULE}"
    elif condition == "C":
        body = f"Task\n{TASK}\nHard constraints\n{listing(targets)}\nSoft preference\n{PREF}\nInvariants (required)\n{listing(invariants)}\nConflict and output rule\n{RULE}"
    else:
        raise ValueError(condition)
    return body + "\n\nSource notice\n" + task["source"]
