"""Lyrics by syllable. '-' joins syllables of a word, '/' = phrase pinned to its own note. Each line is ([syllables of each word in the original line], new line); the totals must match."""
LY={
"V1":[
  ([2, 2],'Tee-bo ba-by'),
  ([1, 1, 1, 2, 2, 1, 1],'I hit my / week-ly / li-mit you / see'),
  ([1, 1],'by three'),
  ([1, 1, 2, 1, 1],'on a / Mon-day my / dear'),
  ([2, 2],'Tee-bo ba-by'),
  ([1, 2, 1, 1, 2, 2],'so hur-ry / hit the re-set / to-night'),
],
"V2":[
  ([2, 2],'Tee-bo ba-by'),
  ([1, 2, 1, 4, 1],'Claude gave us / dou-ble / u-sage for / free'),
  ([1, 1],'yip-pee'),
  ([1, 1, 1, 1, 1, 1],"don't let / Da-ri-o / win"),
  ([2, 2],'Tee-bo ba-by'),
  ([1, 2, 1, 1, 2, 2],'so hur-ry / hit the re-set / to-night'),
],
"BR1":[
  ([1, 1, 1, 1, 1, 1, 1],'think of / all the / apps / un-shipped'),
  ([1, 1, 1, 1, 2, 1, 1, 2, 1],'all the / half done / pro-jects / Co-dex / went and / skipped'),
  ([1, 1, 1, 1, 1, 1, 1, 1],"I swear / I'd touch / some grass / but then"),
  ([1, 1, 1, 1, 1, 2, 1],'please / come fix this / old / bro-ken / script'),
],
"V3":[
  ([2, 2],'Tee-bo ba-by'),
  ([1, 1, 1, 1, 1, 2, 1, 1, 1, 1],'I set the / think-ing / ex-tra / high / way too / high'),
  ([1, 1, 2, 1, 1],'just to / cen-ter a / div'),
  ([2, 2],'Tee-bo ba-by'),
  ([1, 2, 1, 1, 2, 2],'so hur-ry / hit the re-set / to-night'),
],
"V4":[
  ([2, 2],'Tee-bo ho-ney'),
  ([1, 2, 1, 1, 2, 1],'spun twen-ty / a-gents / up at / noon'),
  ([1, 1],'too soon'),
  ([1, 1, 3, 1],'they were / all say-ing / hi'),
  ([2, 2],'Tee-bo ho-ney'),
  ([1, 2, 1, 1, 2, 2],'so hur-ry / hit the re-set / to-night'),
],
"V5":[
  ([2, 2],'Tee-bo cu-tie'),
  ([1, 1, 1, 2, 1, 1, 2],'one post from / you and / time-lines / go wild'),
  ([1, 1],'I smile'),
  ([1, 1, 1, 1, 1, 1],"when you're / ty-ping a / tweet"),
  ([2, 2],'Tee-bo cu-tie'),
  ([1, 2, 1, 1, 2, 2],'so hur-ry / hit the re-set / to-night'),
],
"BR2":[
  ([1, 1, 1, 1, 2, 1],"Sam Alt-man / I've been so / good"),
  ([1, 1, 4, 1, 1, 3],'I would / buy more / cre-dits / if I / thought I / could'),
  ([1, 2, 1, 2, 1, 1],"you've got a / Star-gate / full of / chips"),
  ([1, 1, 1, 1, 2, 1, 1],'go warm / one up / for lit-tle / me'),
],
"V6":[
  ([2, 2],'Tee-bo ba-by'),
  ([2, 1, 2, 1, 2, 1],'I ran to / Claude while / wait-ing for / you'),
  ([1, 1],"it's true"),
  ([1, 1, 1, 1, 1, 1],"and it / told me I'm / right"),
  ([2, 2],'Tee-bo ba-by'),
  ([1, 2, 1, 1, 2, 2],'so hur-ry / hit the re-set / to-night'),
],
"OUT":[
  ([2, 1, 1, 2, 2],'hur-ry / all my / to-kens / are gone'),
  ([2, 2],'hur-ry / to-night'),
],
}
def syls(t): return [s for w in t.replace("/"," ").split() for s in w.split("-")]
def plain(t): return " ".join(t.replace("/"," ").replace("-","").split())
if __name__=="__main__":
    bad=0
    for v,L in LY.items():
        for o,n in L:
            a,b=sum(o),len(syls(n))
            if a!=b: bad+=1; print("MISMATCH",v,a,b,o,"|",n)
    print("lines",sum(map(len,LY.values())),"mismatches",bad)
