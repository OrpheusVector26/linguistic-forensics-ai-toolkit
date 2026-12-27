"""Provisional IFS + Schema Mode keyword suggestions. Hypotheses only."""
RULES=[("Manager","Healthy Adult/Coping","control|plan|perfect|must"),
("Firefighter","Coping","shut down|numb|escape|binge"),
("Exile","Child","hurt|alone|ashamed|small"),
("Self","Healthy Adult","calm|curious|compassion")]
import re
def suggest(text):
    t=text.lower()
    return [{"ifs":a,"schema":b,"confidence":"low","basis":p}
            for a,b,p in RULES if re.search(p,t)] or [{"ifs":"unmapped","confidence":"none"}]
