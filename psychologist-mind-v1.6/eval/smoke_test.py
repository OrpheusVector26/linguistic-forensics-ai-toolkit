import sys; sys.path.insert(0,".")
from psych.cognitive_load_markers import analyze
from psych.parts_schema_mapper import suggest
assert analyze("I guess maybe it was sort of around then")["confidence"]=="low"
assert suggest("I have to stay in control or I shut down")
print("smoke ok")
