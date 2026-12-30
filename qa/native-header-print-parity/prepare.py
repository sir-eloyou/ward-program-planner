from pathlib import Path
p=Path('mobile/pdf-proof.cjs');s=p.read_text()
def once(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
once('const sampleFields={"Title":"Sacrament Meeting with a Special Program","Ward / Branch":"Maple Valley Example Branch","Stake / District":"Cedar Mountain Example Stake"};', 'const sampleFields={"Title":"Sacrament Meeting","Ward / Branch":"Sample Ward","Stake / District":"Example Stake"};')
once(' for(const [label,value] of Object.entries(sampleFields))await act(async()=>field(label).props.onChangeText(value));',' for(const [label,value] of Object.entries(sampleFields))await act(async()=>field(label).props.onChangeText(value));\n await act(async()=>field("Not recorded").props.onChangeText("17"));')
once(' await press("Preview");await press("Program design");\n for(let header=1;header<6;header++)',' await press("Preview");await press("Program design");\n await press("Border");await press(frames[7]);await press("Icon");await press(marks[1]);\n for(let header=1;header<6;header++)')
p.write_text(s)
print('QA-only fixture matches native device sample: Sacrament Meeting, Sample Ward, Example Stake, attendance 17, frame 7 / symbol 1 / typography 0.')
