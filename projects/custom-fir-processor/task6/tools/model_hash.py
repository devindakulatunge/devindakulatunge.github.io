"""Strict fitted-model fingerprint, allowing harmless EDA presentation changes.

For the single-module flat Verilog export only, pure wire declarations can
appear in another order. Their exact declarations are sorted, not discarded.
All other non-comment Verilog must remain identical. SDF permits only DATE
changes. This does not authorize reusing activity on a changed circuit.
"""
import re,hashlib

def normalized_model_sha256(path):
    text=open(path).read()
    if path.endswith('.vo'):
        text=re.sub(r'^\s*//[^\n]*\n','',text,flags=re.M)
        assert len(re.findall(r'^module\s',text,re.M))==1
        pattern=r'^wire [^=\n]*;\n'
        declarations=sorted(re.findall(pattern,text,re.M))
        text=re.sub(pattern,'',text,flags=re.M)+'\nWIRE_DECLARATIONS\n'+''.join(declarations)
    else:
        assert path.endswith('.sdo')
        text=re.sub(r'\(DATE\s+"[^"]*"\)','(DATE OMITTED)',text)
    return hashlib.sha256(text.encode('utf-8')).hexdigest()
