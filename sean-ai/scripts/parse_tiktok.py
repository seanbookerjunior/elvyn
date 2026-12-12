"""Parse TikTok 'Direct Messages.txt' into chats: {handle: [(ts, who, text), ...]} oldest first."""
import re, sys, json
HDR = re.compile(r'^>>> Chat History with (.+)::\s*$')
MSG = re.compile(r'^(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}) UTC ([^:]+): ?(.*)$')
def parse(path, me='seanwavy'):
    chats, cur, last = {}, None, None
    for line in open(path, encoding='utf-8'):
        line = line.rstrip('\n')
        m = HDR.match(line)
        if m:
            cur = m.group(1); chats[cur] = []; last = None; continue
        m = MSG.match(line)
        if m and cur:
            who = 'sean' if m.group(2) == me else 'lead'
            last = [m.group(1), who, m.group(3)]
            chats[cur].append(last)
        elif last is not None and line.strip():
            last[2] += '\n' + line
    for k in chats: chats[k].reverse()
    return chats
if __name__ == '__main__':
    c = parse(sys.argv[1]); json.dump(c, open(sys.argv[2], 'w'))
    print(len(c), sum(len(v) for v in c.values()))
