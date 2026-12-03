import re
import shutil
from datetime import datetime
from pathlib import Path

TIMESTAMP_DIR_RE = re.compile(r"^\d{4}_\d{2}_\d{2}-\d{2}_\d{2}_\d{2}$")
SCREENSHOT_DIR_RE = re.compile(r"^\d{8}_screenshot$")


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
) -> Path:
    """
    跑完檢查後，將時間戳資料夾、截圖資料夾與額外產出全部移入同一個批次資料夾。
    回傳該批次資料夾的 Path。
    """
    src = Path(source_dir).resolve()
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
    move_all_to_batch_folder()