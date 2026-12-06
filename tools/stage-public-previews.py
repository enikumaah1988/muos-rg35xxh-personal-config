import argparse, json, shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

parser=argparse.ArgumentParser()
for option in ("input","output","font"):
    parser.add_argument("--"+option,required=True,type=Path)
args=parser.parse_args()
root=args.input
data=json.loads((root/'render-references.json').read_text(encoding='utf-8'))
inputs=json.loads((root/'public-inputs.json').read_text(encoding='utf-8'))
font=ImageFont.truetype(str(args.font),15)
for name,prefix in [('mono','M'),('retro','R')]:
    dest=args.output/name
    dest.mkdir(parents=True,exist_ok=True)
    for i in range(1,16):
        row=data['frames'][f'{prefix}{i:02d}']
        assert not any(a.startswith('firmware:') for a in row.get('art_sources',[]))
        src=root/row['output']
        with Image.open(src) as img:
            assert img.size==(640,480)
            img.save(dest/src.name,optimize=True)
    shutil.copyfile(root/name/f'{prefix}12-screensaver.gif',dest/f'{prefix}12-screensaver.gif')
    with Image.open(root/f'{name}-contact-sheet.png') as overview:
        overview.convert('RGB').quantize(colors=96).save(dest/f'{name}-contact-sheet.png',optimize=True)
    board=Image.new('RGB',(990,1615),'#1a1e24')
    d=ImageDraw.Draw(board)
    for i,n in enumerate((2,3,4,5,6,7)):
        for j,(suffix,label) in enumerate((('', '先頭選択'),('-unfocused','選択なし（比較用）'),('-alternate-focus','次項目を選択'))):
            key=f'{prefix}{n:02d}{suffix}'
            x=5+j*330
            y=5+i*268
            with Image.open(root/data['frames'][key]['output']) as img:
                board.paste(img.resize((320,240),Image.Resampling.LANCZOS),(x,y))
            d.text((x,y+242),f'{prefix}{n:02d} {label}',font=font,fill='white')
    board.convert('RGB').quantize(colors=96).save(dest/f'{prefix}02-selection-states.png',optimize=True)
    board=Image.new('RGB',(660,294),'#1a1e24')
    d=ImageDraw.Draw(board)
    for i,k in enumerate(('normal','low','charge','offline')):
        p=root/'comparisons'/f'{prefix}02-header-{k}-crop.png'
        with Image.open(p) as img:board.paste(img,(10,8+i*72))
        d.text((10,54+i*72),k,font=font,fill='white')
    board.convert('RGB').quantize(colors=96).save(dest/f'{prefix}02-header-states.png',optimize=True)
    records={k:{'file':Path(v['output']).name,'metrics':v.get('metrics'),'layers':v.get('layers'),
                'assets':v.get('art_sources',v.get('boot',{}).get('source',v.get('source'))),
                'settings':{a:b for a,b in v.get('effective_ini',{}).items()
                            if a.split('.',1)[0] in ('background','battery','bluetooth','network','font','header','footer','grid','misc','list','date')}}
             for k,v in data['frames'].items() if k.startswith(prefix) and len(k)==3}
    (dest/'render-references.json').write_text(json.dumps({**inputs[name],'font_sha256':data['font_sha256'],'frames':records},indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(name,len(list(dest.iterdir())),len(inputs[name]['retained_original_art']))
