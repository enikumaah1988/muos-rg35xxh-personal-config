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


def checked(path):
    if ".." in path.parts:
        raise ValueError("親ディレクトリへの参照は使えません")
    path = path.absolute()
    for item in (path, *path.parents):
        if item.is_symlink() or item.is_junction():
            raise ValueError("リンクとジャンクションは使えません")
    return path


def offline_root(path):
    root = checked(path)
    if root == Path(root.anchor) or not root.is_dir():
        raise ValueError("PC上の独立した作業ディレクトリが必要です")
    if os.name == "nt":
        from ctypes import windll

        if windll.kernel32.GetDriveTypeW(root.anchor) != 3:
            raise ValueError("Windowsで固定ディスクとして認識される作業ルートを指定してください")
    return root


def local(root, path, *, name=None, exists=True):
    target = checked(path if path.is_absolute() else root / path)
    if not target.is_relative_to(root) or any(part.upper() == "MUOS" for part in target.parts):
        raise ValueError("指定したオフライン作業ルート外へのアクセスはできません")
    if name and target.name != name:
        raise ValueError(f"対象名は {name} に限定されます")
    if (exists or target.exists()) and not target.is_file():
        raise ValueError("通常ファイルが必要です")
    return target


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def confirmed_names(raw):
    return {s.strip().lower() for s in raw.decode("utf-8-sig").splitlines()
            if s.strip() and not s.strip().startswith("#")}


def duplicate_labels(data, confirmed):
    labels = {}
    for key in sorted(confirmed_names(confirmed)):
        name = data.get(key,key)
        labels.setdefault(name.casefold(), []).append(key)
    return [keys for keys in labels.values() if len(keys) > 1]


def updated(raw, overrides, confirmed):
    data = mapping(raw)
    allowed = confirmed_names(confirmed)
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


def create_exclusive(path,data):
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation",choices=["plan","apply","restore"])
    p.add_argument("folder",type=Path,help="作業ルートからの相対パス、またはその内側の絶対パス")
    p.add_argument("--root",required=True,type=Path,help="PC上の専用オフライン作業ルート")
    p.add_argument("--overrides",type=Path)
    p.add_argument("--confirmed",type=Path)
    p.add_argument("--expect",help="現在の作業コピーのSHA-256")
    a=p.parse_args(argv)
    root=offline_root(a.root)
    path=local(root,a.folder,name="folder.json")
    raw=path.read_bytes()
    backup=local(root,path.with_name("folder.json.before-abbreviations"),exists=False)
    receipt=local(root,path.with_name("folder.json.abbreviations-record.json"),exists=False)
    if a.operation=="restore":
        if a.expect!=digest(raw):
            raise ValueError("復元対象の現在のSHA-256が一致しません。手動で作業コピーを照合してください")
        expected=json.loads(local(root,receipt).read_text(encoding="utf-8"),object_pairs_hook=unique)
        saved=local(root,backup).read_bytes()
        if expected!=record(root,path,backup,saved,raw) or saved==raw:
            raise ValueError("記録・保全コピー・適用後の状態が一致しません。手動で照合してください")
        mapping(saved)
        if path.read_bytes()!=raw:
            raise ValueError("復元対象が並行して編集されました")
        replace(path,saved)
        print("restored SHA-256",digest(saved))
        return
    if not(a.overrides and a.confirmed):
        p.error("--overrides and --confirmed are required")
    confirmed=local(root,a.confirmed).read_bytes()
    new=updated(raw,local(root,a.overrides).read_bytes(),confirmed)
    if mapping(raw)==mapping(new):
        new=raw
    collisions=duplicate_labels(mapping(new),confirmed)
    for keys in collisions:
        print("WARNING: duplicate base label (regardless of count suffix):",", ".join(keys))
    print("current SHA-256",digest(raw))
    print("planned SHA-256",digest(new))
    before=json.dumps(mapping(raw),ensure_ascii=False,indent=2).splitlines()
    after=json.dumps(mapping(new),ensure_ascii=False,indent=2).splitlines()
    print("\n".join(difflib.unified_diff(before,after,fromfile="current",tofile="planned",lineterm="")))
    if a.operation=="plan" or new==raw:
        return
    if collisions:
        raise ValueError("名称の重複を解消してから適用してください")
    if a.expect!=digest(raw):
        raise ValueError("適用前のSHA-256が一致しません")
    if backup.exists() or receipt.exists():
        raise ValueError("既存の保全コピーまたは記録があります。上書きは行いません")
    create_exclusive(backup,raw)
    create_exclusive(receipt,(json.dumps(record(root,path,backup,raw,new),ensure_ascii=False,indent=2)+"\n").encode("utf-8"))
    if path.read_bytes()!=raw:
        raise ValueError("適用前に別の編集を検出しました。保全コピーと記録を手動で照合してください")
    replace(path,new)


def record(root,path,backup,before,after):
    return {"version":1,"target":path.relative_to(root).as_posix(),
            "backup":backup.relative_to(root).as_posix(),
            "before_sha256":digest(before),"after_sha256":digest(after),"backup_sha256":digest(before)}


if __name__=="__main__":
    try:
        main()
    except (ValueError,OSError) as exc:
        raise SystemExit(str(exc)) from None

