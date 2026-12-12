"""Build Sean's voice library from parsed TikTok chats.
Usage: python3 -I build_library.py chats.json out_library.json
Each example = the last few messages before one of Sean's reply blocks + that block.
Names, handles, links, cashtags, phones and emails are stripped."""
import json, re, sys, collections
import gender_guesser.detector as gg
from wordfreq import zipf_frequency

CUTOFF = '2026-10-26'          # after this some replies were automated
EXCLUDE_CHATS = {'abodebydani', 'dylaneatontrains', 'yuh_mumma_man97', 'soyalejandrapardo',
                 'pardoalejandra2_', 'ace17_0', 'itsjustmilli_', '.brand3n', '97thquitebitterbeing'}
TEMPLATE_BITS = ['thanks for contacting backwards hat guy', 'calendly.com', 'interested in 1:1 coaching',
                 'interested in the 1:1', '1:1 coaching or', 'only take on 5 people', 'skool.com',
                 'elvynlabs', 'mod everyday', '$seanbooker', 'set up a community',
                 'discord', 'patreon', 'seanwavy', 'im driving', 'give me a few', 'free tier']
SCAM_BITS = ['cash app you', 'bless you with', 'honey ♥', 'sugar mommy', 'sugar daddy']

KEEP_WORDS = {'will','hope','grace','may','june','rose','mark','bill','joy','faith','art','sunny','rich','chase',
              'guy','king','bro','max','man','dawg','gang','unc','son','sir','miss','summer','ray','page','frank',
              'young','brown','king','queen','love','honey','baby','babe','angel','star','sky','dawn','april',
              'august','dean','drew','gene','hunter','cash','jack','jordan','kobe','lebron','god','jesus','allah',
              'christian','muslim','african','asian','black','white','pat','sean','backwards','hat','ok','ken',
              'van','don','les','will','sky','autumn','winter','spring','tiktok','hinge','tinder','bumble','snap'}
EXTRA_NAMES = {'alex','carter','pickney','chaminade','wavy'}
det = gg.Detector(case_sensitive=False)
def is_name(tok, sentence_start):
    low = tok.lower()
    if low in EXTRA_NAMES: return True
    if low in KEEP_WORDS or len(low) < 3: return False
    if low in {'ill','im','ive','id','its','thats','dont','cant','wont'}: return False
    if det.get_gender(low) in ('unknown', 'andy'): return False
    common = zipf_frequency(low, 'en') >= 4.2   # very common english word that is also a name
    if common: return False
    if tok[0].isupper() and not sentence_start: return True
    return zipf_frequency(low, 'en') < 3.6 or tok[0].isupper()

URL = re.compile(r'https?://\S+|www\.\S+|\b\S+\.(com|net|org|io|co)\S*', re.I)
AT = re.compile(r'@[\w.]+')
CASH = re.compile(r'\$[A-Za-z][\w]+')
PHONE = re.compile(r'\+?\d[\d\s().-]{8,}\d')
EMAIL = re.compile(r'\S+@\S+\.\S+')
def scrub(text, handles):
    t = EMAIL.sub('[email]', text); t = URL.sub('[link]', t); t = AT.sub('[handle]', t)
    t = CASH.sub('[cashtag]', t); t = PHONE.sub('[number]', t)
    for h in handles:
        if len(h) > 3: t = re.sub(re.escape(h), '[handle]', t, flags=re.I)
    out, start = [], True
    for piece in re.split(r'(\W+)', t):
        if piece and piece.isalpha() and is_name(piece, start): out.append('[name]')
        else: out.append(piece)
        if piece and piece.strip():
            start = bool(re.search(r'[.!?\n]\s*$', piece)) if not piece.isalpha() else False
    return ''.join(out)

TOPICS = {
 'texting':      r'\btext|texting|snap|replied|reply|respond|message|\bdm\b|double text|dry|emoji|left (me )?on (read|delivered)',
 'ghosting':     r'ghost|ignor|left (me )?on (read|delivered)|stopped (replying|texting|talking)|not (replying|responding)|leaves? me on|went cold|pull(ing|ed)? away|distant',
 'approaching':  r'approach|walk up|go up to|talk to her (in person|irl)|in person|cold approach|at the gym|in class|on (my|the) bus|nervous to talk|shoot (my|your) shot|shot my shot|rizz|pull(ing)? (a|this|her|girls)',
 'dates':        r'\bdate\b|dates|ask(ed|ing)? her out|hang ?out|link up|kiss|hug|touch|first date|second date|movie|bowling|mini golf|dinner|coffee',
 'confidence':   r'confiden|insecur|shy|anxi|nervous|self.?esteem|height|tall|short|looks|ugly|virgin|scared|afraid|fear|overthink|awkward|rejection|reject',
 'exes':         r'\bex\b|exes|broke up|break ?up|get her back|moved on|my ex|back together',
 'other_guys':   r'other guy|another guy|jealous|talking to (someone|other)|her ex|friend zone|friendzone|best friend',
 'relationship': r'girlfriend|\bgf\b|relationship|situationship|commit|exclusive|cheat|official|feelings',
 'apps':         r'hinge|tinder|bumble|dating app|profile|bio\b|match(es|ed)?\b|swipe',
 'mixed_signals':r'mixed signal|hot and cold|does she like|if she likes|interested in me|leading me on|what does (it|this|that) mean|playing (me|games)',
 'self_improvement': r'\bgym\b|workout|discipline|lock in|money|school|college|job|career|goal|habit|fitness|weight|business|grind',
 'serious':      r'suicid|kill myself|end it all|self.?harm|cutting myself|depress|abuse|hit me|hurt myself|want to die',
 'hype_thanks':  r'thank|appreciate|lets go|let\'s go|proud|helped me|it worked|she said yes|got her number|we kissed|update',
}
TOPIC_RE = {k: re.compile(v, re.I) for k, v in TOPICS.items()}

def main(src, dst):
    chats = json.load(open(src))
    handles = [h for h in chats if h]
    lib = []; seen = set()
    for h, msgs in chats.items():
        if not h or h in EXCLUDE_CHATS: continue
        allt = ' '.join(m[2].lower() for m in msgs)
        if any(b in allt for b in SCAM_BITS): continue
        i = 0
        while i < len(msgs):
            if msgs[i][1] != 'sean': i += 1; continue
            j = i
            while j < len(msgs) and msgs[j][1] == 'sean': j += 1
            block = msgs[i:j]; ctx = msgs[max(0, i-6):i]
            i = j
            if block[0][0] >= CUTOFF or not ctx or ctx[-1][1] != 'lead': continue
            texts = [m[2].strip() for m in block if m[2].strip()]
            texts = [t for t in texts if not re.fullmatch(r'(https?://\S+\s*)+', t)]
            if not texts: continue
            joined = ' '.join(texts).lower()
            if any(b in joined for b in TEMPLATE_BITS): continue
            key = joined[:80]
            if key in seen: continue
            seen.add(key)
            lead_text = ' '.join(m[2] for m in ctx if m[1] == 'lead')
            hay = lead_text + ' ' + joined
            topics = [k for k, r in TOPIC_RE.items() if r.search(hay)]
            if not topics:
                topics = ['small_talk'] if len(joined.split()) < 8 else ['general']
            lib.append({
                'id': f'tt{len(lib)+1:04d}',
                'date': block[0][0][:10],
                'topics': topics,
                'context': [{'who': 'guy' if m[1] == 'lead' else 'sean', 'text': scrub(m[2], handles)} for m in ctx],
                'reply': [scrub(t, handles) for t in texts],
                'words': len(joined.split()),
            })
    json.dump(lib, open(dst, 'w'), indent=1, ensure_ascii=False)
    c = collections.Counter(t for e in lib for t in e['topics'])
    print(len(lib), 'examples'); print(c.most_common())

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
