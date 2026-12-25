import re
SUB=[(r"\b(tebow|teebow|tibo|tivo|tee bow|t bow|t bone|tebo|thibaut|tee bo|t bo|tea bow|tee-bo|teabow|tibbo|tiebo)\b","teebo"),(r"\bcodecs\b","codex"),(r"\bopen ai\b","openai"),(r"\bcode x\b|\bcode ex\b|\bkodex\b","codex"),(r"\balt man\b","altman"),(r"\bstar gate\b","stargate"),(r"\bun shipped\b","unshipped"),(r"\bclawed\b|\bclod\b","claude"),(r"\bre set\b","reset"),(r"\byip ee\b|\byippie\b","yippee"),(r"\bdaario\b|\bdari o\b|\bdarrio\b","dario"),(r"\bcute y\b","cutie"),(r"\b20\b","twenty"),(r"\bgoing to\b","gonna"),(r"\b1\b","one")]
def norm(t):
    t=re.sub(r"[^a-z0-9' ]"," ",t.lower().replace("-"," ")); t=re.sub(r"\s+"," ",t)
    for a,b in SUB: t=re.sub(a,b,t)
    return t.replace("'","").split()
