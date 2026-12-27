import sys; sys.path.insert(0, sys.argv[1]); import hardcoded_clone_path as h
C="/home/claude/"+"argo"  # clone-path: not a path (probe input)
cases=[("x.py",'R = "%s"; print("clone-path: not a path")\n'%C,"marker in string (py)",[1]),
("x.py",'R = "%s"  # clone-path: not a path\n'%C,"marker in comment (py)",[]),
("x.sh",'R="%s"; echo "clone-path: not a path"\n'%C,"marker in string (sh)",[1]),
("x.sh",'R="%s"  # clone-path: not a path\n'%C,"marker in comment (sh)",[]),
("x.sh",'echo "a #b" %s\n'%C,"# inside double quotes then path (sh)",[1]),
("x.sh","echo 'a #b' %s\n"%C,"# inside single quotes then path (sh)",[1]),
("x.sh",'echo a#b %s\n'%C,"# mid-word is not a comment (sh)",[1]),
]
bad=0
for f,src,name,want in cases:
    got=[n for n,_ in h.flagged(f,src)]
    ok=got==want; bad+= not ok
    print(("PASS" if ok else "WRONG"), name, "got",got,"want",want)
print("WRONG=%d"%bad)
