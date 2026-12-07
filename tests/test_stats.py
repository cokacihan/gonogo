import json
import re

from gonogo.stats import ROOT, blocks, stale_blocks, write_readme


def test_readme_claims_match_replay_and_check_scope():
    stats = json.loads((ROOT / "docs/stats.json").read_text(encoding="utf-8"))
    stats["cli"] = dict.fromkeys(("why_hth", "why_tlc", "impact_sched", "impact_health", "impact_lib", "suggest_tlc"), "")
    generated = blocks(stats)
    replay = stats["impact_replay"]
    assert f"selected no unit tests for {replay['zero_test_prs']} PRs" in generated["impact_replay"]
    assert f"{replay['unmapped_files']} of {replay['source_files']}" in generated["impact_replay"]
    assert "marked README blocks" in generated["pitch"] and "`modes`" in generated["pitch"]


def test_quickstart_for_both_shells():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    quickstart = readme.split("## Quickstart", 1)[1].split("### In the browser", 1)[0]
    for shell, python in [("bash", "python"), ("powershell", r".\.venv\Scripts\python.exe")]:
        commands = re.search(rf"```{shell}\n(.*?)```", quickstart, re.S)
        assert commands, shell
        examples = [line for line in commands[1].splitlines() if " -m gonogo " in line]
        assert examples[0] == f"{python} -m gonogo why HTH-001"
    assert all(s in quickstart for s in ("INCOMPLETE", "ISF-HTH-001", "140/561", "57/227"))


def test_generated_blocks_are_replaced_wholesale(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("a\n<!-- gonogo:x -->\nold 1\nold 2\n<!-- /gonogo:x -->\nb\n<!-- gonogo:y --><!-- /gonogo:y -->\n",
                      encoding="utf-8")
    done = write_readme(readme, {"x": "new", "y": "| t |", "z": "unused"})
    text = readme.read_text(encoding="utf-8")
    assert done == ["x", "y"]
    assert "old" not in text and "<!-- gonogo:x -->\nnew\n<!-- /gonogo:x -->" in text and "| t |" in text


def test_stale_blocks_are_detected(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("<!-- gonogo:x -->\nsame\n<!-- /gonogo:x -->\n<!-- gonogo:y -->\nold\n<!-- /gonogo:y -->\n",
                      encoding="utf-8")
    assert stale_blocks(readme, {"x": "same", "y": "new"}, skip=set()) == ["y"]
    assert stale_blocks(readme, {"x": "same", "y": "new"}, skip={"y"}) == []
