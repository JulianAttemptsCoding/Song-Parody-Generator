# (verse, "time word ...", end) : parody words on the cover's own word timings
H="{0} so {1} hurry {2} hit {3} the {4} reset {5} tonight"
def hook(w,a,b,ts,e): return (f"{a} Teebo {b} {w} "+" ".join(f"{t} {x}" for t,x in zip(ts,"so hurry hit the reset tonight".split())),e)
T=[("15.1 Teebo 16.18 baby",17.3),("17.64 I 17.92 hit 18.2 my 18.5 weekly 19.16 limit 20.0 you 20.35 see 21.5 by 21.8 three",23.3),("24.08 on 24.5 a 24.8 Monday 25.7 my 26.06 dear",27.1),hook("baby",27.26,27.7,[28.54,29.32,29.84,30.3,30.7,31.46],33),
("38.54 Teebo 39.14 baby",40.3),("40.6 cause 40.86 Claude 41.25 already 42.05 gave 42.4 us 42.75 two 43.15 ex 44.3 what's 44.75 next",46.2),("47.16 don't 47.7 let 47.96 Dario 49.0 win",50),hook("baby",50.12,50.52,[51.88,52.2,52.76,53.3,53.64,54.38],56),
("60.76 think 62.04 of 62.42 all 63.08 the 63.6 apps 64.18 unshipped",65.4),("65.52 all 66.3 the 66.86 half 67.3 done 67.68 refactors 69.0 that 69.3 Codex 70.42 skipped",71.8),("72.1 I 72.74 swear 73.36 I'd 73.82 touch 74.3 some 74.9 grass 75.5 but 75.9 then",76.4),("76.46 who's 77.64 gonna 78.9 fix 79.4 this 80.0 broken 80.96 script",82),
("82.2 Teebo 83.2 baby",84.6),("85.7 I 86.2 set 86.6 the 86.92 thinking 87.6 to 88.06 extra 88.9 high 89.6 oh 90.02 my",91.4),("91.88 just 92.6 to 92.96 center 93.9 a 94.28 div",95.3),hook("baby",95.5,95.9,[96.74,97.44,98.02,98.6,98.9,99.5],101),
("105.82 Teebo 106.7 honey",108.2),("108.6 I 109.0 spun 109.32 up 109.66 twenty 110.18 agents 110.84 at 111.22 noon 112.4 too 112.8 soon",114.3),("115.1 they 115.42 were 115.74 all 116.05 saying 116.6 hi",117.8),hook("honey",118.2,118.76,[119.7,120.04,120.64,121.16,121.48,122.1],123.6),
("128.34 Teebo 129.5 cutie",130.6),("130.74 one 131.34 tweet 131.7 from 132.08 you 132.4 and 132.64 timelines 133.5 go 133.95 wild 134.9 I 135.28 smiled",136.6),("137.34 when 138.14 I 138.48 saw 138.8 you 139.2 typing",140.1),hook("cutie",140.2,141.06,[142.0,142.72,143.3,143.9,144.2,144.88],146.4),
("151.4 tell 152.3 Sam 152.8 Altman 154.0 I've 154.4 been 155.1 good",155.85),("155.95 I 156.6 would 157.28 buy 157.7 more 158.1 credits 158.7 if 159.0 I 159.48 thought 159.92 I 160.5 could",161.8),("162.2 you've 162.9 got 163.38 a 163.7 Stargate 165.0 full 165.56 of 166.12 chips",167),("167.1 go 168.3 warm 168.9 one 169.36 up 170.22 like 171.0 Santa 171.8 would",173),
("174.19 Teebo 174.74 baby",175.6),("175.72 I 176.15 opened 176.75 Claude 177.24 while 177.6 waiting 178.2 for 178.56 you 179.86 it's 180.42 true",181.7),("182.7 and 183.1 it 183.5 told 183.95 me 184.25 I'm 184.6 right",185.6),hook("baby",185.7,186.28,[187.08,187.86,188.46,189.0,189.32,190.0],191.6),
("193.24 hurry 193.9 my 194.2 context 194.7 is 194.95 compacting 195.74 tonight",198),("199.4 hurry 201.0 tonight",203.2)]
def words():
    for s,e in T:
        p=s.split(); w=[(float(p[i]),p[i+1]) for i in range(0,len(p),2)]
        for i,(t,x) in enumerate(w): yield t,(w[i+1][0] if i+1<len(w) else e),x
if __name__=="__main__": open("guide/words.txt","w").write("\n".join(sorted({w for _,_,w in words()})))
