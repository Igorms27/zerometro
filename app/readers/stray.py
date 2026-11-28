"""Stray (PC, Steam).

O save (Unreal Engine 4, formato GVAS) fica em
`%LOCALAPPDATA%\\Hk_project\\Saved\\SaveGames\\<usuario>\\Slots\\Slot_*\\Data.sav`.
No final do arquivo, `ActivitiesState` guarda o status de cada um dos 12 capítulos
(`EActivity::ACT_*`) e de cada sub-objetivo (`EObjective::OBJ_*`), e `StatCounts`
guarda o tempo de jogo (`OnInGameTick`, em ms) e `OnGameCompleted`.
"""
import glob
import os
import re
import struct

from . import base as common

ID, NAME, PLATFORM = "stray", "Stray", "PC · Steam"
STEAM_APPID = "1332010"
LABELS = {"base": "História principal"}

# (chave EActivity, nome do capítulo em PT-BR, horas médias estimadas — total ~5.0h)
CHAPTERS = [
    ("ACT_InsideTheWall", "Dentro da Muralha", 0.25),
    ("ACT_DeadCity", "Cidade Morta", 0.35),
    ("ACT_B12Flat", "O Apartamento", 0.30),
    ("ACT_SlumsP1", "A Favela", 0.70),
    ("ACT_Rooftops", "Os Telhados", 0.45),
    ("ACT_SlumsP2", "A Favela — Parte 2", 0.55),
    ("ACT_DeadEnd", "Beco Sem Saída", 0.40),
    ("ACT_Sewers", "Os Esgotos", 0.35),
    ("ACT_AntVillage", "Vila das Formigas", 0.20),
    ("ACT_Midtown", "Centro", 0.75),
    ("ACT_Jail", "Prisão", 0.45),
    ("ACT_ControlRoom", "Sala de Controle", 0.25),
]

_ACT_RE = re.compile(rb"EActivity::(ACT_[A-Za-z0-9_]+)\x00.*?EActivityStatus::([A-Za-z0-9_]+)\x00", re.S)
_OBJ_RE = re.compile(rb"EObjective::(OBJ_[A-Za-z0-9_]+)\x00.*?EObjectiveStatus::([A-Za-z0-9_]+)\x00", re.S)


def save_dirs():
    base = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
    root = os.path.join(base, "Hk_project", "Saved", "SaveGames")
    patterns = [
        os.path.join(root, "*", "Slots", "Slot_*"),
        os.path.join(root, "Slots", "Slot_*"),
    ]
    out = []
    for pat in patterns:
        out += [d for d in glob.glob(pat) if os.path.isdir(d)]
    return out


def _stat_u64(buf, name):
    token = name + b"\x00"
    idx = buf.find(token)
    if idx < 0 or idx + len(token) + 8 > len(buf):
        return 0
    return struct.unpack_from("<Q", buf, idx + len(token))[0]


def read_save(path):
    with open(path, "rb") as f:
        b = f.read()
    if b[:4] != b"GVAS" or b"HKSaveGame" not in b[:4096]:
        raise ValueError("not_stray_save")

    start = b.rfind(b"StatCounts\x00")
    if start < 0:
        start = b.rfind(b"ActivitiesState\x00")
    if start < 0:
        raise ValueError("sem_atividades_stray")
    tail = b[start:]

    ticks_ms = _stat_u64(tail, b"OnInGameTick")
    completed = _stat_u64(tail, b"OnGameCompleted") > 0

    acts_raw = []
    for m in _ACT_RE.finditer(tail):
        act, st = m.group(1).decode(), m.group(2).decode()
        if not acts_raw or acts_raw[-1][0] != act:
            acts_raw.append((act, st, m.start(), m.end()))

    if not acts_raw:
        raise ValueError("sem_capitulos_stray")

    activities = {}
    for idx, (act, st, _s, end) in enumerate(acts_raw):
        nxt = acts_raw[idx + 1][2] if idx + 1 < len(acts_raw) else len(tail)
        chunk = tail[end:nxt]
        seen_objs = []
        for om in _OBJ_RE.finditer(chunk):
            oid, ost = om.group(1).decode(), om.group(2).decode()
            if not seen_objs or seen_objs[-1][0] != oid:
                seen_objs.append((oid, ost))
        done_objs = sum(1 for _, ost in seen_objs if ost == "Completed")
        inprog_objs = sum(1 for _, ost in seen_objs if ost == "InProgress")
        activities[act] = dict(status=st, done=done_objs, total=len(seen_objs), inprog=inprog_objs)

    return dict(playH=round(ticks_ms / 3_600_000, 1), completed=completed, activities=activities)


def analyze(st):
    acts = st["activities"]
    finished_flag = bool(st.get("completed"))
    segs = []
    current_label = ""
    for num, (key, title, hours) in enumerate(CHAPTERS, 1):
        info = acts.get(key, {})
        status = info.get("status", "Hidden")
        if finished_flag or status == "Completed":
            frac, done = 1.0, True
        elif status == "InProgress":
            total = info.get("total", 0)
            if total > 0:
                raw = (info.get("done", 0) + (0.3 if info.get("inprog") else 0.0)) / total
                frac = max(0.1, min(0.95, raw))
            else:
                frac = 0.5
            done = False
            current_label = "Cap. %d · %s" % (num, title)
        else:
            frac, done = 0.0, False
        segs.append(dict(title=title, h=hours, frac=frac, done=done))

    finished = finished_flag or all(s["done"] for s in segs)
    if finished:
        current_label = "Zerado"
    return dict(
        current="base",
        current_label=current_label,
        contents=[common.build_content("base", segs, finished=finished, ndigits=2)],
    )


def latest(cache):
    found = common.find_latest(save_dirs(), "Data.sav")
    if not found:
        return None
    path, mtime = found

    def compute():
        st = read_save(path)
        res = analyze(st)
        label = res.pop("current_label", "")
        res.update(
            playH=st["playH"],
            saveFile=label or os.path.basename(path),
            saveDate=int(mtime * 1000),
            cover=None,
            source="save",
        )
        return res

    return common.cached(cache, (ID, path, mtime), compute)
