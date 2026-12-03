import re
import shutil
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path

TIMESTAMP_DIR_RE = re.compile(r"^\d{4}_\d{2}_\d{2}-\d{2}_\d{2}_\d{2}$")
SCREENSHOT_DIR_RE = re.compile(r"^\d{8}_screenshot$")


def find_latest_output_xml(search_dir: Path, output_xml: Path | str | None = None) -> Path | None:
    """取得指定的 output.xml，或自動在 search_dir（及時間戳子資料夾）中找最新的 output.xml。"""
    if output_xml is not None:
        p = Path(output_xml).resolve()
        return p if p.is_file() else None

    candidates: list[Path] = []
    direct_xml = search_dir / "output.xml"
    if direct_xml.is_file():
        candidates.append(direct_xml)

    for child in search_dir.iterdir():
        if child.is_dir():
            sub_xml = child / "output.xml"
            if sub_xml.is_file():
                candidates.append(sub_xml)

    if not candidates:
        return None

    return max(candidates, key=lambda p: p.stat().st_mtime)


def check_robot_all_passed(xml_path: Path) -> tuple[bool, str]:
    """
    解析 Robot Framework 的 output.xml，檢查所有 Test Case 是否皆為 PASS。
    回傳 (是否全部PASS, 說明訊息)。
    """
    tree = ET.parse(xml_path)
    root = tree.getroot()

    test_elements = root.findall(".//test")
    if not test_elements:
        return False, f"在 {xml_path} 中找不到任何 <test> 項目，為安全起見不搬移資料。"

    total = len(test_elements)
    failed_tests: list[str] = []

    for test_el in test_elements:
        test_name = test_el.attrib.get("name", "<未命名測試>")
        # Robot Framework 6 以前 <status status="PASS"> 為子節點；RF 7+ 可能在 <status> 子節點或屬性
        status_el = test_el.find("./status")
        status_val = (
            status_el.attrib.get("status", "").upper()
            if status_el is not None
            else test_el.attrib.get("status", "").upper()
        )
        if status_val != "PASS":
            failed_tests.append(f"{test_name} ({status_val or 'UNKNOWN'})")

    if failed_tests:
        preview = ", ".join(failed_tests[:10])
        more_msg = f" ...等共 {len(failed_tests)} 項" if len(failed_tests) > 10 else ""
        return False, (
            f"共有 {len(failed_tests)}/{total} 個測試未 PASS，不搬移資料：{preview}{more_msg}"
        )

    return True, f"全部 {total}/{total} 個 Robot 測試皆為 PASS。"


def is_run_artifact(path: Path, exclude_names: set[str]) -> bool:
    if path.name in exclude_names:
        return False
    if not path.is_dir():
        return False
    return bool(TIMESTAMP_DIR_RE.match(path.name) or SCREENSHOT_DIR_RE.match(path.name))


def move_all_to_batch_folder(
    source_dir: Path | str = ".",
    batch_root: Path | str = "batch_runs",
    batch_name: str | None = None,
    extra_paths: list[Path | str] | None = None,
    keep_names: set[str] | None = None,
    output_xml: Path | str | None = None,
) -> Path | None:
    """
    先檢查 Robot Framework 測試結果是否全部為 PASS；
    全部 PASS 才將時間戳資料夾、截圖資料夾與額外產出移入同一個批次資料夾。
    若未全部 PASS，則不建立/不搬移資料並回傳 None。
    """
    src = Path(source_dir).resolve()
    xml_path = find_latest_output_xml(src, output_xml=output_xml)

    if xml_path is None:
        print("❌ 找不到 Robot Framework 的 output.xml，為避免誤搬移已終止。")
        return None

    print(f"🔍 檢查 Robot 結果檔案: {xml_path}")
    all_passed, reason = check_robot_all_passed(xml_path)
    if not all_passed:
        print(f"⛔ {reason}")
        return None

    print(f"✅ {reason}")

    root = Path(batch_root).resolve()
    folder_name = batch_name or datetime.now().strftime("%Y%m%d_%H%M%S")
    batch_dir = root / folder_name
    batch_dir.mkdir(parents=True, exist_ok=True)

    protected = {
        "__pycache__",
        ".git",
        ".vscode",
        root.name,
        *(keep_names or set()),
    }

    targets: list[Path] = []

    for item in sorted(src.iterdir(), key=lambda p: p.name):
        if item.resolve() == batch_dir:
            continue
        if is_run_artifact(item, protected):
            targets.append(item)

    if extra_paths:
        for p in extra_paths:
            candidate = Path(p).resolve()
            if candidate.exists() and candidate.resolve() != batch_dir and candidate.name not in protected:
                if candidate not in targets:
                    targets.append(candidate)

    for item in targets:
        dest = batch_dir / item.name
        if dest.exists():
            if dest.is_dir():
                shutil.rmtree(dest)
            else:
                dest.unlink()
        shutil.move(str(item), str(dest))
        print(f"[MOVED] {item.name} -> {dest}")

    print(f"\n✅ 全部已集中至資料夾: {batch_dir}")
    return batch_dir


if __name__ == "__main__":
    # 若 output.xml 不在目前資料夾或子資料夾，可傳入 output_xml="路徑/output.xml"
    move_all_to_batch_folder()