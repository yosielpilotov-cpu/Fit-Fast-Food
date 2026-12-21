import glob,sys
from PIL import Image
fs=sorted(glob.glob('st_*.jpg'));n=int(sys.argv[2]) if len(sys.argv)>2 else 5;o=Image.new('RGB',(400*n,711*((len(fs)+n-1)//n)))
for i,f in enumerate(fs):o.paste(Image.open(f).resize((400,711),3),(i%n*400,i//n*711))
o.save(sys.argv[1])
