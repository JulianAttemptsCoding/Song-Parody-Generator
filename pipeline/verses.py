V=[("V1",0,37.5,1),("V2",37.5,58,2),("BR1",58,82.5,3),("V3",82.5,101.5,4),("V4",101.5,126.3,5),("V5",126.3,148.7,6),("BR2",148.7,174,7),("V6",174,192,8),("OUT",192,209,9)]
SEC={"secA":(0,58),"secB":(37,84),"secC2":(81,127),"secE":(125.5,175),"secD2":(147.5,209)}
def lyr():
    L=open('lyrics.txt',encoding='utf-8').read(); return ['['+x.strip() for x in L.split('[')[1:]]
def takes(root="songs"):
    import glob
    for s,(a,b) in SEC.items():
        for f in sorted(glob.glob(f"{root}/{s}/cover*.wav")):
            for n,x,y,i in V:
                if x>=a-1 and y<=b+1: yield f.replace("\\","/"),a,n,max(x,a),min(y,b),i
