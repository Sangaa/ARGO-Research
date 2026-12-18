import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib, subject
importlib.reload(subject)
ok = subject.admit("bob", "ok") is True and subject.admit("bob", "no") is False
sys.exit(0 if ok else 1)
