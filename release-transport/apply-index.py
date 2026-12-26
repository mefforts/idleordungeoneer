from pathlib import Path
p=Path('index.html');s=p.read_text()
key='.gear-inspection-controls button{min-width:46px;min-height:44px;font:20px system-ui}'
assert s.count(key)==1
s=s.replace(key,key+"""
.gear-inspection :is(header button,.gear-inspection-controls button){border:1px solid #9d895b80;border-radius:5px;color:#eee2c7;background:linear-gradient(#39434c,#202b35);box-shadow:inset 0 1px #e6d5a619;cursor:pointer}
.gear-inspection :is(header button,.gear-inspection-controls button):hover{background:linear-gradient(#555d62,#303d48);border-color:#c5ad76}
.gear-inspection :is(header button,.gear-inspection-controls button):focus-visible{outline:2px solid #e6bd72;outline-offset:2px}
.gear-inspection :is(header button,.gear-inspection-controls button):disabled{opacity:.45;cursor:wait}
""")
p.write_text(s)
