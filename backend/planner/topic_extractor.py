import re

HEADING = re.compile(r"^(unit|module|chapter)\s*[-:]?\s*([IVXLCDM]+|\d+)\b\s*[-:–.]?\s*(.*)$", re.I)
STOP = re.compile(r"^(?:text\s*books?|reference\s*books?|references|bibliography|recommended reading)\b", re.I)
SKIP = re.compile(r"^(?:course code|course title|credits|contact hours|course outcomes?|course objectives?|page\s+\d+|syllabus)\b", re.I)

def extract_structured_topics(text):
    result, seen = [], set()
    module = "General"
    stopped = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        heading = HEADING.match(line)
        if heading:
            module = f"{heading[1].title()} {heading[2].upper()}"
            stopped = False
            line = heading[3].strip()
        elif STOP.match(line):
            stopped = True
            continue
        elif stopped or SKIP.match(line):
            continue
        if ":" in line:
            label, content = line.split(":", 1)
            if content.strip():
                line = content
        for part in re.split(r"[,;](?![^()]*\))", line):
            topic = re.sub(r"^(?:[•*–-]|\d+[.)])\s*", "", part.strip()).strip(" .;:")
            key = (module, topic.casefold())
            if len(topic) < 2 or not any(c.isalpha() for c in topic) or key in seen:
                continue
            seen.add(key)
            result.append({"subject": module, "topic": topic})
    return result

def extract_topics(text):
    return [item["topic"] for item in extract_structured_topics(text)]
