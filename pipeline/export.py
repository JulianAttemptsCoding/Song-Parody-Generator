import sys,soundfile as sf
x,r=sf.read(sys.argv[1],dtype="float32")
with sf.SoundFile(sys.argv[2],"w",r,2,format="MP3",subtype="MPEG_LAYER_III",compression_level=0.0,bitrate_mode="CONSTANT") as f:
    for i in range(0,len(x),44100): f.write(x[i:i+44100])
