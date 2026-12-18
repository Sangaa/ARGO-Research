import hashlib,sys,os
h=hashlib.sha256(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"subject.py"),"rb").read()).hexdigest()
sys.exit(0 if h=="9af7016c1f7d39539cae17015c2929da83149f8fbc2a1d96ed35352684e7a5ea" else 1)
