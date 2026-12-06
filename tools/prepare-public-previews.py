"""レビュー専用の入力を作り、公開条件を確認できない画像を差し替える。"""
import argparse
import hashlib
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
from zipfile import ZIP_DEFLATED, ZipFile

from PIL import Image, ImageDraw, ImageFont


def digest(data):
    return hashlib.sha256(data).hexdigest()


def original_hashes(path):
    with ZipFile(path) as archive:
        return {digest(archive.read(p)) for p in archive.namelist() if not p.endswith("/")}


def substitute_images(folder, font):
    glyphs = ("explore collection history apps info config reboot shutdown folder file task archive music video image manual app general connect custom core language power storage backup device tester thirdparty screenshot activity tag a b").split()
    for name in glyphs:
        im = Image.new("RGBA", (64, 64))
        draw = ImageDraw.Draw(im)
        draw.rounded_rectangle((9, 9, 55, 55), 8, outline="white", width=3)
        draw.text((32,32), name[:1].upper(), font=ImageFont.truetype(str(font), 25), fill="white", anchor="mm")
        im.save(folder / f"{name}.png")
    headers = ("bluetooth_active bluetooth_normal network_active network_normal capacity_70 capacity_10 capacity_charging_70").split()
    for name in headers:
        im = Image.new("RGBA", (64, 64))
        draw = ImageDraw.Draw(im)
        draw.line((7, 32, 17, 32), fill="white", width=4)
        label = ("B" if name.startswith("bluetooth") else "W" if name.startswith("network")
                 else "+" if "charging" in name else "!" if name.endswith("_10") else "E")
        draw.text((36, 32), label, font=ImageFont.truetype(str(font), 34), fill="white", anchor="mm")
        im.save(folder / f"{name}.png")
    for role, label in (("bootlogo","起動"),("charge","充電"),("reboot","再起動"),("shutdown","終了")):
        im = Image.new("RGB",(640,480),"#111111")
        draw = ImageDraw.Draw(im)
        draw.text((320,219),label,font=ImageFont.truetype(str(font),36),fill="white",anchor="mm")
        draw.text((320,275),"素材未掲載・レビュー用代替",font=ImageFont.truetype(str(font),22),fill="white",anchor="mm")
        im.save(folder/f"{role}.bmp")
    for i in range(16):
        im=Image.new("RGB",(640,480),"#111111")
        draw=ImageDraw.Draw(im)
        x=(128,224,320,416,512,416,320,224)[i//2]
        draw.ellipse((x-10,220,x+10,240),fill="#b0b0b0")
        draw.text((320,335),"動作確認用の代替動画",font=ImageFont.truetype(str(font),22),fill="white",anchor="mm")
        im.save(folder/f"sample-{i:02d}.png")
    subprocess.run(["ffmpeg","-v","error","-y","-framerate","2","-i",str(folder/"sample-%02d.png"),
                    "-vf","fps=30","-c:v","libx264","-pix_fmt","yuv420p",str(folder/"screensaver.mp4")],check=True)


def filtered(source, output, originals, dummy):
    with ZipFile(source) as archive, ZipFile(output,"w",compression=ZIP_DEFLATED) as result:
        known=set()
        for info in archive.infolist():
            name=info.filename
            if info.is_dir():
                continue
            body=archive.read(info)
            if name.endswith((".ini",".json")) or name=="active.txt" or digest(body) in originals:
                result.writestr(name,body)
                known.add(name)
        for p in dummy.glob("*.png"):
            if p.name.startswith("sample-"):
                continue
            for module in ("default","header","footer"):
                dest=f"glyph/{module}/{p.name}"
                if dest not in known:
                    result.write(p,dest)
        for role in ("bootlogo","reboot","shutdown"):
            if not any(f"{prefix}image/{role}{ext}" in known for prefix in ("640x480/","") for ext in (".png",".bmp")):
                result.write(dummy/f"{role}.bmp",f"image/{role}.bmp")
        if not any(p in known for p in ("image/screensaver.mp4","640x480/image/screensaver.mp4")):
            result.write(dummy/"screensaver.mp4","image/screensaver.mp4")
        return sorted(n for n in known if not n.endswith((".ini",".json",".txt")))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for n in ("mono","retro","originals","font","renderer","frontend","overrides","output"):
        p.add_argument("--"+n,required=True,type=Path)
    args=p.parse_args()
    with TemporaryDirectory() as work:
        temp=Path(work)
        substitute_images(temp,args.font)
        media={}
        for theme in ("mono","retro"):
            source=getattr(args,theme)
            allowed=original_hashes(args.originals) if theme=="retro" else set()
            media[theme]={"original_package_sha256":digest(source.read_bytes()),
                          "retained_original_art":filtered(source,temp/f"{theme}.muxthm",allowed,temp)}
        subprocess.run([sys.executable,str(args.renderer),"--mono",str(temp/"mono.muxthm"),
                        "--retro",str(temp/"retro.muxthm"),"--font",str(args.font),
                        "--frontend",str(args.frontend),"--overrides",str(args.overrides),"--output",str(args.output)],check=True)
        (args.output/"public-inputs.json").write_text(json.dumps(media,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
