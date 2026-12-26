from pathlib import Path
p=Path('index.html');s=p.read_text()
changes={
'.gear-inspection header button{font-size:24px;width:42px;height:42px;flex:0 0 42px}':'.gear-inspection header button{font-size:24px;width:42px;height:42px;flex:0 0 42px}.gear-inspection :is(header,.gear-inspection-controls) button{border:1px solid #947951;color:#e7d4ae;background:linear-gradient(165deg,#343c43,#121820 82%);border-radius:6px;box-shadow:inset 0 1px #fff2,0 3px 5px #080c1280}.gear-inspection button:focus-visible{outline:2px solid #e7c589;outline-offset:2px}',
'#gearInspectZoom[aria-pressed="true"]{background:#5c6d72;color:#fff}':'#gearInspectZoom[aria-pressed="true"]{background:linear-gradient(150deg,#385c62,#1f3438);color:#f6efd8;border-color:#c4a26a}'
}
for prev,next in changes.items():
 assert s.count(prev)==1, prev
 s=s.replace(prev,next)
p.write_text(s)

