"""オフラインのFriendly Folder作業コピーを差分更新する。"""
import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path
import tempfile


def unique(items):
    out = {}
    for key, value in items:
        if key in out:
            raise ValueError(f"JSONに重複するキーがあります: {key}")
        out[key] = value
    return out


def mapping(raw):
    data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=unique)
    if not isinstance(data, dict) or any(not isinstance(v, str) for v in data.values()):
        raise ValueError("文字列を値とするJSONオブジェクトが必要です")
    return data


def local(path, expected=None):
    path = path.absolute()
    if expected and path.name != expected:
        raise ValueError(f"対象名は {expected} に限定されます")
    for p in (path, *path.parents):
        if p.is_symlink() or p.is_junction():
            raise ValueError("リンク経由の変更はできません")
    if any(a.upper() == "MUOS" for a in path.parts) or not path.is_file():
        raise ValueError("SD上のMUOSとは別のオフライン作業コピーを指定してください")
    return path


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def updated(raw, overrides, confirmed):
    data = mapping(raw)
    terms = [s.strip() for s in confirmed.decode("utf-8-sig").splitlines() if s.strip() and not s.startswith("#")]
    allowed = {s.lower() for s in terms}
    for key, value in mapping(overrides).items():
        if not key.isascii() or key != key.lower() or key not in allowed or key not in data:
            raise ValueError(f"既存定義と確認済みフォルダー名の両方が必要です: {key}")
        if not value or len(value) > 12 or any(ord(c)<32 for c in value):
            raise ValueError(f"略称が不正です: {key}")
        data[key] = value
    return (json.dumps(data,ensure_ascii=False,indent=2)+"\n").encode("utf-8")


def replace(path, data):
    fd,temp=tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp,path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation",choices=["plan","apply","restore"])
    p.add_argument("folder",type=Path)
    p.add_argument("--overrides",type=Path)
    p.add_argument("--confirmed",type=Path)
    p.add_argument("--expect",help="現在の作業コピーのSHA-256")
    a=p.parse_args(argv)
    path=local(a.folder,"folder.json")
    raw=path.read_bytes()
    backup=path.with_name("folder.json.before-abbreviations")
    if a.operation=="restore":
        if a.expect!=digest(raw):
            raise ValueError("復元対象の現在のSHA-256が一致しません")
        saved=local(backup).read_bytes()
        mapping(saved)
        replace(path,saved)
        print("restored SHA-256",digest(saved))
        return
    if not(a.overrides and a.confirmed):
        p.error("--overrides and --confirmed are required")
    new=updated(raw,local(a.overrides).read_bytes(),local(a.confirmed).read_bytes())
    if mapping(raw)==mapping(new):
        new=raw
    print("current SHA-256",digest(raw))
    print("planned SHA-256",digest(new))
    before=json.dumps(mapping(raw),ensure_ascii=False,indent=2).splitlines()
    after=json.dumps(mapping(new),ensure_ascii=False,indent=2).splitlines()
    print("\n".join(difflib.unified_diff(before,after,fromfile="current",tofile="planned",lineterm="")))
    if a.operation=="plan" or new==raw:
        return
    if a.expect!=digest(raw):
        raise ValueError("適用前のSHA-256が一致しません")
    with backup.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())
    replace(path,new)


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError) as exc:
        raise SystemExit(str(exc)) from None

