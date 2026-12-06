"""AndromedaのテーマZIPから640×480の静的レビュー画像を生成する。"""
import argparse
import configparser
import functools
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile

from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageStat, ImageChops
import resvg_py

W, H = 640, 480
SCREENS = (
    ("boot", "", ""), ("main-menu", "muxlaunch", "メインメニュー"),
    ("system-selection", "muxplore", "ゲーム機種選択"), ("game-list", "muxplore", "ゲーム"),
    ("collection", "muxcollect", "コレクション"), ("history", "muxhistory", "プレイ履歴"),
    ("applications", "muxapp", "アプリ"), ("settings", "muxconfig", "設定"),
    ("information", "muxinfo", "端末情報"), ("game-details", "muxoption", "ゲーム詳細"),
    ("dialogue", "muxlaunch", "メインメニュー"), ("screensaver", "", ""),
    ("reboot", "", ""), ("shutdown", "", ""), ("charge", "", ""),
)
MAIN = list(zip(("ゲーム","コレクション","プレイ履歴","アプリ","端末情報","設定","再起動","電源オフ"),
                ("explore","collection","history","apps","info","config","reboot","shutdown")))
SYSTEMS = [(n,"folder") for n in ("8ビット機","16ビット機","携帯ゲーム機","アーケード","パズル","アクション","シミュレーション","その他")]
GAMES = [(n,"file") for n in ("星めぐり","雲の向こうへ続く長い冒険と七つの灯台の物語","水辺の散歩","夕暮れの時計塔","まるい迷路","小さな探検隊","月夜の列車","静かな森","空色の港","光る庭","砂の小道")]
APPS = [(n,k) for n,k in (("ツール","task"),("アーカイブ","archive"),("音楽","music"),("動画","video"),("画像","image"),("資料","manual"),("サンプル A","app"),("サンプル B","app"))]
SETTINGS = [(n,k) for n,k in (("一般","general"),("接続","connect"),("カスタマイズ","custom"),("コア","core"),("言語","language"),("電源","power"),("ストレージ","storage"),("バックアップ","backup"))]
INFO = [(n,k) for n,k in (("端末情報","device"),("ストレージ容量","storage"),("入力テスト","tester"),("第三者ライセンス","thirdparty"),("スクリーンショット","screenshot"),("活動の概要","activity"))]


def rgb(value):
    try:
        return ImageColor.getrgb("#"+str(value).removeprefix("#"))
    except ValueError:
        return (255,255,255)


def parse_ini(data):
    parser=configparser.ConfigParser(interpolation=None,strict=False,inline_comment_prefixes=(";",))
    parser.read_string(data.decode("utf-8-sig"))
    return {f"{s.lower()}.{k.upper()}":v.strip() for s in parser for k,v in parser[s].items()}


def defaults(path):
    if not path:
        return {}
    src=path.read_text(encoding="utf-8")
    init=src.split("void init_theme_config",1)[1].split("static ",1)[0]
    fields=dict(re.findall(r"theme->([\w.]+)\s*=\s*(0x[0-9a-fA-F]+|-?\d+)\s*;",init))
    result={}
    for section,key,field,kind in re.findall(r'\{"([^"]+)",\s*"([^"]+)",\s*THEME_OFF\(([\w.]+)\),\s*(theme_\w+)\}',src):
        if field in fields:
            result[f"{section}.{key}"]=f"{int(fields[field],0):06X}" if kind=="theme_hex" else str(int(fields[field],0))
    return result


class Theme:
    def __init__(self,path,stock,override,base,font,header_title):
        self.file=ZipFile(path)
        self.names=set(self.file.namelist())
        self.stock=stock
        self.override=override
        self.base=base
        self.font_path=font
        self.header_title=header_title
        self.package_sha256=hashlib.sha256(path.read_bytes()).hexdigest()
        self.alt=self.file.read("active.txt").decode().strip() if "active.txt" in self.names else ""
        self.assets=set()

    def layers(self,module):
        values=self.base.copy()
        layers=[]
        for name in ("global","default",module):
            for key in (f"640x480/scheme/{name}.ini",f"scheme/{name}.ini"):
                if key in self.names:
                    values.update(parse_ini(self.file.read(key)))
                    layers.append("package:"+key)
                    break
        alt=f"alternate/{self.alt}.ini"
        if self.alt and alt in self.names:
            values.update(parse_ini(self.file.read(alt)))
            layers.append("package:"+alt)
        if self.override and (p:=self.override/f"{module}.ini").is_file():
            values.update(parse_ini(p.read_bytes()))
            layers.append("firmware-override:"+p.name)
        return values,layers

    def find(self,paths,fallback=True):
        for name in paths:
            if name in self.names:
                self.assets.add("package:"+name)
                return name,self.file.read(name)
        if fallback and self.stock:
            for name in paths:
                if (p:=self.stock/name).is_file():
                    self.assets.add("firmware:"+name)
                    return name,p.read_bytes()
        return None,None

    def image(self,paths,size=None,fallback=True):
        name,data=self.find(paths,fallback)
        if not name:
            return None
        if name.endswith(".svg"):
            data=resvg_py.svg_to_bytes(svg_string=data.decode("utf-8-sig"))
        im=Image.open(io.BytesIO(data)).convert("RGBA")
        if size:
            im.thumbnail(size,Image.Resampling.LANCZOS)
        return im

    @functools.lru_cache
    def font(self,size):
        return ImageFont.truetype(str(self.font_path),size)


def gradient(first,last,alpha=255):
    a,b=rgb(first),rgb(last)
    strip=Image.new("RGBA",(1,H))
    strip.putdata([tuple(round(x+(y-x)*i/(H-1)) for x,y in zip(a,b))+(alpha,) for i in range(H)])
    return strip.resize((W,H))


def rgba(s,key,colour,alpha=255):
    return rgb(s.get(key,colour))+(integer(s,key+"_ALPHA",alpha),)


def integer(s,key,default):
    try:
        return int(s.get(key,default))
    except (ValueError,TypeError):
        return default


def layer(im):
    icon=Image.new("RGBA",im.size)
    return icon,ImageDraw.Draw(icon)


def fit_text(draw,xy,value,font,fill,width,anchor="lm"):
    if draw.textlength(value,font=font)>width:
        while value and draw.textlength(value+"…",font=font)>width:
            value=value[:-1]
        value+="…"
    draw.text(xy,value,font=font,fill=fill,anchor=anchor)


def tinted(im,colour):
    filled=Image.new("RGBA",im.size,colour)
    filled.putalpha(im.getchannel("A").point(lambda a:a*colour[3]//255))
    return filled


def glyph(theme,im,module,name,xy,size,colour=None,grid=False,opacity=255):
    stems=[]
    if grid:
        stems.extend([f"image/grid/{module}/{name}",f"image/grid/default/{name}"])
    stems.extend([f"glyph/{module}/{name}",f"glyph/default/{name}"])
    paths=[prefix+stem+ext for prefix in ("640x480/","") for stem in stems for ext in (".svg",".png")]
    art=theme.image(paths,(size,size))
    if art:
        if colour:
            mask=art.getchannel("A")
            art=Image.blend(art,tinted(art,colour[:3]+(255,)),colour[3]/255)
            art.putalpha(mask)
        if opacity<255:
            art.putalpha(art.getchannel("A").point(lambda a:a*opacity//255))
        im.alpha_composite(art,(round(xy[0]-art.width/2),round(xy[1]-art.height/2)))


def status(theme,im,s,title,mode="normal",wifi=True,bluetooth=True,footer=True):
    head=integer(s,"header.HEADER_HEIGHT",42)
    foot=integer(s,"footer.FOOTER_HEIGHT",42)
    overlay,d=layer(im)
    d.rectangle((0,0,W-1,head-1),fill=rgba(s,"header.HEADER_BACKGROUND","151515",0))
    fp=theme.font(integer(s,"font.FONT_HEADER_SIZE",0) or 20)
    for section,key,txt in (("date","DATETIME","12:34"),("header","HEADER_TEXT",title)):
        if section=="header" and not theme.header_title:
            continue
        align=integer(s,f"{section}.{key}_ALIGN",1)
        left=integer(s,f"{section}.PADDING_LEFT",0)
        right=integer(s,f"{section}.PADDING_RIGHT",0)
        x,anchor={2:(W//2,"mm"),3:(W-right,"rm")}.get(align,(left,"lm"))
        fit_text(d,(x,head//2),txt,fp,rgba(s,f"{section}.{key}_TEXT" if section=="date" else f"{section}.{key}","E8E8E8",integer(s,"date.DATETIME_ALPHA",255)),260,anchor)
    if footer:
        d.rectangle((0,H-foot,W-1,H-1),fill=rgba(s,"footer.FOOTER_BACKGROUND","151515",0))
        fp=theme.font(integer(s,"font.FONT_FOOTER_SIZE",0) or 18)
        col=rgba(s,"footer.FOOTER_TEXT","E8E8E8")
        for x,txt in [(41,"決定"),(143,"戻る")]:
            d.text((x,H-foot//2),txt,font=fp,fill=col,anchor="lm")
    im.alpha_composite(overlay)
    if footer:
        for x,name in ((25,"a"),(127,"b")):
            glyph(theme,im,"footer",name,(x,H-foot//2),19,rgba(s,"navigation.NAV_"+name.upper()+"_GLYPH","E8E8E8"))
    bt="active" if bluetooth else "normal"
    wi="active" if wifi else "normal"
    for x,name,colour in [
        (W-86,"bluetooth_"+bt,rgba(s,"bluetooth.BLUETOOTH_"+bt.upper(),"76839C" if bluetooth else "666666")),
        (W-57,"network_"+wi,rgba(s,"network.NETWORK_"+wi.upper(),"76839C" if wifi else "666666")),
        (W-25,{"normal":"capacity_70","low":"capacity_10","charge":"capacity_charging_70"}[mode],
         rgba(s,"battery.BATTERY_"+{"normal":"NORMAL","low":"LOW","charge":"ACTIVE"}[mode],"E8E8E8")),
    ]:
        glyph(theme,im,"header",name,(x,head//2),24,colour)


def base_screen(theme,s,module):
    c=s.get("background.BACKGROUND","151515")
    g=s.get("background.BACKGROUND_GRADIENT_COLOR",c) if integer(s,"background.BACKGROUND_GRADIENT_DIRECTION",0) else c
    im=gradient(c,g,integer(s,"background.BACKGROUND_ALPHA",255))
    wall=theme.image([p+f"image/wall/{module}.png" for p in ("640x480/","")],fallback=False)
    if wall:
        im.alpha_composite(wall.resize((W,H),Image.Resampling.LANCZOS))
    return im


def dummy_art(im,box):
    x,y,w,h=box
    overlay,d=layer(im)
    d.rounded_rectangle((x,y,x+w,y+h),radius=9,fill=(27,40,46,255))
    d.ellipse((x+w*.62,y+h*.13,x+w*.81,y+h*.33),fill=(213,174,114,255))
    for i,c in enumerate(((90,128,119,255),(54,90,100,255),(34,59,71,255))):
        d.polygon([(x+3,y+h-4),(x+3,y+h*(.66+i*.08)),(x+w*.25,y+h*(.39+i*.11)),(x+w*.56,y+h*(.68+i*.05)),(x+w-3,y+h*(.39+i*.15)),(x+w-3,y+h-4)],fill=c)
    im.alpha_composite(overlay)


def grid_layout(theme,im,s,module,items,focus):
    cols=integer(s,"grid.COLUMN_COUNT",4)
    rows=integer(s,"grid.ROW_COUNT",2)
    dx=integer(s,"grid.COLUMN_WIDTH",0) or W//cols
    dy=integer(s,"grid.ROW_HEIGHT",0) or 164
    x0=integer(s,"grid.LOCATION_X",0)
    y0=integer(s,"grid.LOCATION_Y",0) or 48
    w=integer(s,"grid.CELL_WIDTH",132)
    h=integer(s,"grid.CELL_HEIGHT",130)
    radius=integer(s,"grid.CELL_RADIUS",8)
    fp=theme.font(integer(s,"font.FONT_LIST_SIZE",0) or 18)
    for i,(label,name) in enumerate(items[:cols*rows]):
        x=x0+i%cols*dx+(dx-w)//2
        y=y0+i//cols*dy+(dy-h)//2
        state="FOCUS" if i==focus else "DEFAULT"
        pre=f"grid.CELL_{state}_"
        overlay,d=layer(im)
        d.rounded_rectangle((x,y,x+w-1,y+h-1),radius,fill=rgba(s,pre+"BACKGROUND","151515"),
                            outline=rgba(s,pre+"BORDER","729186",0),width=max(1,integer(s,"grid.CELL_BORDER_WIDTH",1)))
        fit_text(d,(x+w//2,y+h-22),label,fp,rgba(s,pre+"TEXT","E8E8E8"),w-8,"mm")
        im.alpha_composite(overlay)
        recolour=integer(s,pre+"IMAGE_RECOLOUR_ALPHA",0)
        col=rgba(s,pre+"IMAGE_RECOLOUR","FFFFFF",recolour) if recolour else None
        glyph(theme,im,module,name,(x+w//2,y+h//2-15),min(62,w-10,h-30),col,grid=True,opacity=integer(s,pre+"IMAGE_ALPHA",255))
    return {"columns":cols,"rows":rows,"location":[x0,y0],"cell":[w,h],"pitch":[dx,dy]}


def list_layout(theme,im,s,module,items,focus,right):
    head=integer(s,"header.HEADER_HEIGHT",42)
    foot=integer(s,"footer.FOOTER_HEIGHT",42)
    height=integer(s,"misc.CONTENT_HEIGHT",H-42-42-4)
    size=integer(s,"misc.CONTENT_ITEM_HEIGHT",0)
    count=integer(s,"misc.CONTENT_ITEM_COUNT",11)
    pitch=size+2 if size else height//max(1,count)
    shown=max(1,height//max(1,pitch)) if size else max(1,count)
    w=integer(s,"misc.CONTENT_WIDTH",0) or W
    if right and w==W:
        right=False
    if right and focus!=1:
        dummy_art(im,(w+14,head+40,W-w-29,min(248,H-head-foot-60)))
    y0=head+2+integer(s,"misc.CONTENT_PADDING_TOP",0)
    fp=theme.font(integer(s,"font.FONT_LIST_SIZE",0) or 20)
    textpad=integer(s,"font.FONT_LIST_PAD_LEFT",32)
    for i,(label,name) in enumerate(items[:shown]):
        state="FOCUS" if i==focus else "DEFAULT"
        pre=f"list.LIST_{state}_"
        y=y0+i*pitch
        if y>=H-foot:
            break
        overlay,d=layer(im)
        d.rounded_rectangle((0,y,w-1,min(y+pitch-3,H-foot-1)),integer(s,pre+"RADIUS",0),
                            fill=rgba(s,pre+"BACKGROUND","729186" if i==focus else "151515",255 if i==focus else 0))
        fit_text(d,(textpad+4,y+pitch//2),label,fp,rgba(s,pre+"TEXT","E8E8E8"),w-textpad-10)
        im.alpha_composite(overlay)
        glyph(theme,im,module,name,(16,y+pitch//2),19,rgba(s,pre+"GLYPH_RECOLOUR","E8E8E8"))
    return {"configured_count":count,"calculated_rows":shown,"panel_height":pitch,"content_width":w,"art_panel":right}


def render_ui(theme,index,focus,mode,wifi=True,bt=True):
    slug,module,title=SCREENS[index-1]
    ui,layers=theme.layers(module)
    rows={2:MAIN,3:SYSTEMS,4:GAMES,5:GAMES,6:GAMES,7:APPS,8:SETTINGS,9:INFO,
          10:[("星めぐり","info"),("ジャンル　パズル","tag"),("説明　見本のデータ","info")],11:MAIN}[index]
    is_grid=index in (2,3,7,11) and min(integer(ui,"grid.COLUMN_COUNT",0),integer(ui,"grid.ROW_COUNT",0))>0
    theme.assets.clear()
    im=base_screen(theme,ui,module)
    if is_grid:
        metrics=grid_layout(theme,im,ui,module,rows,focus)
    else:
        metrics=list_layout(theme,im,ui,module,rows,focus,index in (4,5,6,10))
    status(theme,im,ui,title,mode,wifi,bt)
    if index==11:
        overlay,d=layer(im)
        d.rectangle((0,0,W,H),fill=(0,0,0,105))
        d.rounded_rectangle((105,143,535,337),radius=integer(ui,"dialogue.DIALOGUE_RADIUS",8),
                            fill=rgba(ui,"dialogue.DIALOGUE_BACKGROUND","151515"),
                            outline=rgba(ui,"dialogue.DIALOGUE_BORDER","777777"),width=2)
        for y,txt,field in [(178,"再起動","TITLE"),(225,"端末を再起動しますか？","CONTENT"),(291,"はい        いいえ","SELECTION")]:
            d.text((320,y),txt,font=theme.font(23),fill=rgba(ui,"dialogue.DIALOGUE_"+field,"E8E8E8"),anchor="mm")
        im.alpha_composite(overlay)
    return im,{"layers":layers,"art_sources":sorted(theme.assets),"metrics":metrics,"effective_ini":ui}


def media(theme,role):
    theme.assets.clear()
    stems=[p+"image/"+role for p in ("640x480/","")]
    paths=[s+ext for s in stems for ext in (".png",".bmp")]
    name,data=theme.find(paths,False)
    if not name and role=="charge":
        im,meta=media(theme,"bootlogo")
        return im,{"fallback":"起動BMPを充電BMPにコピーするAndromedaのパス","boot":meta}
    if not name:
        raise ValueError(f"媒体が見つかりません {role}")
    im=Image.open(io.BytesIO(data)).convert("RGBA")
    meta={"source":name,"size":list(im.size),"sha256":hashlib.sha256(data).hexdigest()}
    if name.endswith(".bmp"):
        return im,meta
    candidates=[f"alternate/{theme.alt}_{role}.json",f"{role}.json"] if theme.alt else [f"{role}.json"]
    cfg_path,cfg_bytes=theme.find(candidates,False)
    cfg=json.loads(cfg_bytes) if cfg_path else {}
    if cfg:
        meta["json"]=cfg_path
        meta["settings"]=cfg
    colour=cfg.get("background_colour","000000")
    bg=gradient(colour,cfg.get("background_gradient_colour",colour))
    alpha=int(cfg.get("png_recolour_alpha",0))
    if alpha>0:
        tint=tinted(im,rgb(cfg.get("png_recolour","FFFFFF"))+(255,))
        im=Image.blend(im,tint,alpha/255)
    bg.alpha_composite(im,((W-im.width)//2,(H-im.height)//2))
    return bg,meta


def video(theme,dest,prefix,ffmpeg,ffprobe):
    name,data=theme.find(["640x480/image/screensaver.mp4","image/screensaver.mp4"],False)
    mp4=dest/f"{prefix}12-screensaver.mp4"
    mp4.write_bytes(data)
    def run(tool,*args):
        return subprocess.check_output([tool,*map(str,args)])
    info=json.loads(run(ffprobe,"-v","error","-show_entries","stream=codec_name,codec_type,width,height,pix_fmt:format=duration","-of","json",mp4))
    duration=float(info["format"]["duration"])
    gif=dest/f"{prefix}12-screensaver.gif"
    run(ffmpeg,"-v","error","-y","-i",mp4,"-filter_complex","fps=12,split[a][b];[a]palettegen[p];[b][p]paletteuse","-loop","0",gif)
    def frame(t):
        return Image.open(io.BytesIO(run(ffmpeg,"-v","error","-ss",t,"-i",mp4,"-frames:v","1","-f","image2pipe","-vcodec","png","-"))).convert("RGB")
    first=frame(0)
    last=frame(max(0,duration-.13))
    seam=round(sum(ImageStat.Stat(ImageChops.difference(first,last)).mean)/3,2)
    return frame(duration*.4),{"source":name,"sha256":hashlib.sha256(data).hexdigest(),"media":info,"seam_mean_rgb_0_to_255":seam}


def sheet(images,labels,target,font,columns,thumb=(320,240)):
    tw,th=thumb
    gutter=14
    tile=th+28
    out=Image.new("RGB",(columns*(tw+gutter)+gutter,((len(images)+columns-1)//columns)*tile+gutter),(26,30,36))
    dr=ImageDraw.Draw(out)
    for i,(p,label) in enumerate(zip(images,labels)):
        x=gutter+i%columns*(tw+gutter)
        y=gutter+i//columns*tile
        with Image.open(p) as img:
            img.thumbnail((tw,th),Image.Resampling.LANCZOS)
            out.paste(img,(x,y))
        dr.text((x,y+th+5),label,font=font,fill=(229,235,239))
    out.save(target)


def generate(args):
    root=args.output
    root.mkdir(parents=True,exist_ok=True)
    cmn=root/"comparisons"
    cmn.mkdir(exist_ok=True)
    entries={}
    index={}
    for prefix,path in (("M",args.mono),("R",args.retro)):
        if not path:
            continue
        theme=Theme(path,args.stock,args.overrides,defaults(args.frontend),args.font,args.header_title)
        dest=root/("mono" if prefix=="M" else "retro")
        dest.mkdir(exist_ok=True)
        main=[]
        for n,(slug,_,title) in enumerate(SCREENS,1):
            pid=f"{prefix}{n:02d}"
            if n in (1,13,14,15):
                im,meta=media(theme,{1:"bootlogo",13:"reboot",14:"shutdown",15:"charge"}[n])
            elif n==12:
                im,meta=video(theme,dest,prefix,args.ffmpeg,args.ffprobe)
            else:
                im,meta=render_ui(theme,n,0,"normal")
            if im.size!=(W,H):
                raise ValueError(f"{pid}: 素材の解像度が640×480ではありません")
            p=dest/f"{pid}-{slug}.png"
            im.convert("RGB").save(p)
            index[pid]={"output":p.relative_to(root).as_posix(),"package_sha256":theme.package_sha256,**meta}
            main.append(p)
        for n in (2,3,4,5,6,7):
            slug=SCREENS[n-1][0]
            for variant,pos in (("unfocused",-1),("alternate-focus",1)):
                im,meta=render_ui(theme,n,pos,"normal")
                p=dest/f"{prefix}{n:02d}-{slug}-{variant}.png"
                im.convert("RGB").save(p)
                index[f"{prefix}{n:02d}-{variant}"]={"output":p.relative_to(root).as_posix(),**meta}
        for kind,wi,bt in (("normal",True,True),("low",True,False),("charge",False,True),("offline",False,False)):
            im,meta=render_ui(theme,2,0,kind if kind!="offline" else "normal",wi,bt)
            p=dest/f"{prefix}02-header-{kind}.png"
            im.convert("RGB").save(p)
            index[f"{prefix}02-header-{kind}"]={"output":p.relative_to(root).as_posix(),**meta}
        sheet(main,[f"{prefix}{i:02d}  {s[0]}" for i,s in enumerate(SCREENS,1)],root/f"{dest.name}-contact-sheet.png",theme.font(15),3)
        entries[prefix]=main
    if len(entries)==2:
        fp=ImageFont.truetype(str(args.font),16)
        for i,(slug,_,_) in enumerate(SCREENS):
            sheet([entries["M"][i],entries["R"][i]],[f"M{i+1:02d} MONO",f"R{i+1:02d} RETRO"],cmn/f"comparison-M{i+1:02d}-R{i+1:02d}-{slug}.png",fp,2,(640,480))
        for n in (2,3,4,5,6,7):
            keys=[f"{p}{n:02d}{s}" for p in ("M","R") for s in ("","-unfocused","-alternate-focus")]
            sheet([root/index[k]["output"] for k in keys],keys,cmn/f"comparison-M{n:02d}-R{n:02d}-selection.png",fp,3)
        keys=[f"{p}02-header-{k}" for p in ("M","R") for k in ("normal","low","charge","offline")]
        crop=[]
        for key in keys:
            with Image.open(root/index[key]["output"]) as img:
                head=integer(index[key]["effective_ini"],"header.HEADER_HEIGHT",42)
                p=cmn/f"{key}-crop.png"
                img.crop((0,0,W,head)).save(p)
                crop.append(p)
        sheet(crop,keys,cmn/"comparison-M02-R02-header-status.png",fp,2,(640,44))
    (root/"render-references.json").write_text(json.dumps({"font_sha256":hashlib.sha256(args.font.read_bytes()).hexdigest(),"frames":index},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ("font","output"):
        parser.add_argument("--"+k,type=Path,required=True)
    for k in ("mono","retro","stock","overrides","frontend"):
        parser.add_argument("--"+k,type=Path)
    parser.add_argument("--ffmpeg",default="ffmpeg")
    parser.add_argument("--ffprobe",default="ffprobe")
    parser.add_argument("--header-title",action="store_true",help="整合する端末設定でタイトルを表示する")
    args=parser.parse_args()
    if not (args.mono or args.retro):
        parser.error("--mono または --retro を指定してください")
    generate(args)


if __name__=="__main__":
    main()
