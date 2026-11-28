"""Leitor de save do Stray (readers/stray.py)."""
import struct

import pytest

from readers import stray


def make_save(activities, ticks_ms=2_182_325, completed=0):
    """Monta um save GVAS mínimo compatível com o leitor do Stray."""
    buf = bytearray(b"GVAS\x02\x00\x00\x00/Script/Hk_project.HKSaveGame\x00")
    buf += b"StatCounts\x00"
    buf += b"OnInGameTick\x00" + struct.pack("<Q", ticks_ms)
    buf += b"OnGameCompleted\x00" + struct.pack("<Q", completed)
    buf += b"ActivitiesState\x00"
    for act, status, objs in activities:
        buf += f"EActivity::{act}\x00EnumProperty\x00EActivity::{act}\x00".encode()
        buf += f"status\x00EActivityStatus::{status}\x00Objectives\x00".encode()
        for oid, ost in objs:
            buf += f"EObjective::{oid}\x00EObjective::{oid}\x00status\x00EObjectiveStatus::{ost}\x00".encode()
    return bytes(buf)


def test_leitura_em_andamento(tmp_path):
    acts = [
        ("ACT_InsideTheWall", "Completed", [("OBJ_InsideTheWall_00", "Completed"), ("OBJ_InsideTheWall_01", "Completed")]),
        ("ACT_DeadCity", "Completed", [("OBJ_DeadCity_00", "Completed")]),
        ("ACT_B12Flat", "InProgress", [
            ("OBJ_B12Flat_00", "Completed"),
            ("OBJ_B12Flat_01", "Completed"),
            ("OBJ_B12Flat_02", "Completed"),
            ("OBJ_B12Flat_03", "InProgress"),
        ]),
        ("ACT_SlumsP1", "Hidden", [("OBJ_SlumsP1_00", "Hidden")]),
    ]
    p = tmp_path / "Data.sav"
    p.write_bytes(make_save(acts, ticks_ms=2_182_325, completed=0))

    st = stray.read_save(str(p))
    assert st["playH"] == 0.6
    assert st["completed"] is False
    assert st["activities"]["ACT_B12Flat"] == dict(status="InProgress", done=3, total=4, inprog=1)

    res = stray.analyze(st)
    c = res["contents"][0]
    assert c["status"] == "andamento"
    assert res["current_label"] == "Cap. 3 · O Apartamento"
    assert c["segs"][0]["done"] is True
    assert c["segs"][1]["done"] is True
    assert c["segs"][2]["done"] is False
    assert 0.7 < c["segs"][2]["frac"] < 0.9
    assert c["segs"][3]["frac"] == 0.0


def test_jogo_zerado(tmp_path):
    acts = [(key, "Completed", []) for key, _, _ in stray.CHAPTERS]
    p = tmp_path / "Data.sav"
    p.write_bytes(make_save(acts, ticks_ms=18_000_000, completed=1))

    st = stray.read_save(str(p))
    res = stray.analyze(st)
    c = res["contents"][0]
    assert st["playH"] == 5.0
    assert c["status"] == "zerado"
    assert c["pct"] == 100.0
    assert res["current_label"] == "Zerado"


def test_save_invalido_dispara_value_error(tmp_path):
    p = tmp_path / "Data.sav"
    p.write_bytes(b"NAO_E_GVAS")
    with pytest.raises(ValueError):
        stray.read_save(str(p))


def test_latest_encontra_save_em_localappdata(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    slot = tmp_path / "Hk_project" / "Saved" / "SaveGames" / "76561198000000000" / "Slots" / "Slot_1"
    slot.mkdir(parents=True)
    (slot / "Data.sav").write_bytes(make_save([("ACT_InsideTheWall", "InProgress", [("OBJ_00", "InProgress")])]))

    res = stray.latest({})
    assert res is not None
    assert res["source"] == "save"
    assert res["saveFile"] == "Cap. 1 · Dentro da Muralha"
    assert res["contents"][0]["status"] == "andamento"
