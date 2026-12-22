import importlib.util, sys, os
P=sys.argv[1]; lib=sys.argv[2]; pin=sys.argv[3]
spec=importlib.util.spec_from_file_location("l",P); L=importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
full=L.E.git(lib,"rev-parse",pin).strip(); cards=L.E.cards_at(lib,full)
d=[(p,L.OLD_FIRST_STATUS(lib,full,p)[0],L.first_status_fp(lib,full,p)[0]) for p in cards]
diff=[x for x in d if x[1]!=x[2]]
print(f"pin={full[:8]} cards={len(cards)} landing_status_differs_old_vs_first_parent={len(diff)}")
for x in diff: print(" ",os.path.basename(x[0]),x[1],"->",x[2])
