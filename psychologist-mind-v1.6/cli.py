import sys,json
from psych.cognitive_load_markers import analyze
from psych.parts_schema_mapper import suggest
from psych.session_memory import SessionMemory
cmd=sys.argv[1] if len(sys.argv)>1 else "help"
if cmd=="markers": print(json.dumps(analyze(" ".join(sys.argv[2:])),indent=2))
elif cmd=="parts": print(json.dumps(suggest(" ".join(sys.argv[2:])),indent=2))
elif cmd=="session-demo": print(SessionMemory("/tmp/session.json").save({"formulation":"demo","risk_flag":False}))
elif cmd=="snn":
    from psych.snn_demo import main; main()
else: print("usage: markers|parts|session-demo|snn")
