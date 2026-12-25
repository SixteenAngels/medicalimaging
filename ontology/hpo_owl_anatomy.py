"""Extract explicit anatomy fillers from HPO OWL equivalent-class restrictions."""
import xml.etree.ElementTree as ET
import re
OWL="{http://www.w3.org/2002/07/owl#}"
RDF="{http://www.w3.org/1999/02/22-rdf-syntax-ns#}"
ALLOWED={"RO_0000052","RO_0001025"}

def extract(source):
    result={}
    for _,node in ET.iterparse(source,events=("end",)):
        if node.tag!=OWL+"Class":continue
        about=node.get(RDF+"about","")
        match=re.search(r"/HP_(\d+)$",about)
        if not match:continue
        key="HP:"+match.group(1)
        links=set()
        for eq in node.findall(OWL+"equivalentClass"):
            for restriction in eq.iter(OWL+"Restriction"):
                prop=restriction.find(OWL+"onProperty")
                filler=restriction.find(OWL+"someValuesFrom")
                if prop is None or filler is None:continue
                rel=prop.get(RDF+"resource","").rsplit("/",1)[-1]
                if rel not in ALLOWED:continue
                uri=filler.get(RDF+"resource","")
                m=re.search(r"/UBERON_(\d+)$",uri)
                if m:links.add((rel.replace("_",":"),"UBERON:"+m.group(1)))
        if links:result.setdefault(key,set()).update(links)
        node.clear()
    return result
