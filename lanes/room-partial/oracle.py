#!/usr/bin/env python3
"""Independent authored score/conservation expectations; no production-library import."""
import copy
from fractions import Fraction
import json
from pathlib import Path
import sys

def score(value):
    if value is None:
        return None
    if value.endswith("½"):
        return Fraction(value[:-1] or "0") + Fraction(1,2)
    return Fraction(value)

def retained(source, observed):
    if isinstance(source, dict):
        return all(k in observed and retained(v, observed[k]) for k,v in source.items())
    if isinstance(source, list):
        return len(source)==len(observed) and all(retained(s,o) for s,o in zip(source,observed))
    return source==observed

def verify(fixture, rows):
    assert len(rows)==len(fixture["cases"])
    total=0
    for case, row in zip(fixture["cases"], rows):
        expected=case["expected"]
        assert row["id"]==case["id"]
        assert row["strict_error"]==("invalid_input" if expected["strict_refuses"] else None) or (
            "error" in expected and row["strict_error"]==expected["error"])
        if "error" in expected:
            assert row["partial"]=={"error":expected["error"]}
            continue
        result=row["partial"]["ok"]
        tables=result["tables"]
        assert result["game_identity_scope"]==case["scope"]
        assert tables["derivation"]["authoritative"] is False
        assert tables["derivation"]["complete_scope"] is False
        assert retained(case["room"],result["observed"]),case["id"]
        excluded=[[x["occurrence_index"],x["reason"]] for x in result["quarantined"]]
        assert excluded==expected["quarantined"],case["id"]
        assert result["accepted_occurrences"]==expected["accepted"]
        assert result["coalesced_occurrences"]==expected["coalesced"]
        count=len(case["room"]["games"])
        assert count==result["accepted_occurrences"]+len(excluded)
        excluded_indices={x[0] for x in excluded}
        repeats=set(result["coalesced_occurrences"])
        assert not excluded_indices & repeats
        assert len(excluded_indices)==len(excluded)
        assert all(0<=x<count for x in excluded_indices | repeats)
        for i in repeats:
            assert any(j not in excluded_indices and case["room"]["games"][j]==case["room"]["games"][i] for j in range(i))
        actual={r["name"]:[score(r["game_points"]),score(r["match_points"])] for r in tables["standings"]["rows"]}
        exp={name:list(map(score,values)) for name,values in expected["standings"].items()}
        assert actual==exp,(case["id"],actual,exp)
        assert len(actual)==len(tables["standings"]["rows"])
        if expected.get("ranks_withheld"):
            assert all(r["rank"] is None for r in tables["standings"]["rows"])
        if "matches" in expected:
            assert tables["pairings"]["kind"]=="team"
            matches={}
            for round_ in tables["pairings"]["table"]["rounds"]:
                assert len(round_["rows"])==1
                r=round_["rows"][0]
                matches[round_["round"]]=[r["white_team"],r["black_team"],score(r["white_pts"]),score(r["black_pts"]),score(r["white_mp"]),score(r["black_mp"]),r["status"]]
                if round_["round"]=="1":
                    assert [b["home_color"] for b in r["boards"]]==expected["round1_home_colors"]
                    assert [(b["home_name"],b["away_name"]) for b in r["boards"]]==[("Ari","Bela"),("Cato","Dina")]
            for key, v in expected["matches"].items():
                assert matches[key]==v[:2]+list(map(score,v[2:6]))+v[6:],(case["id"],key)
            assert set(matches)==set(expected["matches"])
        total+=count
    return total

def main():
    fixture,native,js=map(lambda p: json.loads(Path(p).read_text()),sys.argv[1:])
    observations=verify(fixture,native)
    assert native==js,"full native/WASM DTO/error mismatch"
    rejected=0
    # Plant the same wrong output in both realms; parity alone cannot catch it.
    for path, value in [
        (["accepted_occurrences"],999),
        (["tables","standings","rows",0,"game_points"],"1"),
        (["tables","pairings","table","rounds",1,"rows",0,"white_mp"],"2"),
        (["tables","derivation","authoritative"],True),
    ]:
        corrupt=copy.deepcopy(native)
        node=corrupt[0]["partial"]["ok"]
        for part in path[:-1]:node=node[part]
        node[path[-1]]=value
        try:verify(fixture,corrupt)
        except AssertionError:rejected+=1
    assert rejected==4
    print(json.dumps({"cases":len(native),"observations":observations,"exact_native_wasm_parity":True,"independent_expected_scores":True,"planted_wrong_results_rejected":rejected,"scope":"authored caller room projections only; no live provider claim"}))

if __name__=="__main__":
    main()
