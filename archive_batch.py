from pathlib import Path
import sys
from collect_run_artifacts import move_all_to_batch_folder


def main() -> None:
    generated_files = [
        Path("output.xlsx"),  # 若有產出 Excel 或報表，可一併收進同一個批次資料夾
    ]
    result = move_all_to_batch_folder(
        source_dir=".",
        batch_root="batch_runs",
        extra_paths=generated_files,
        keep_names={"results"},  # 不想被搬走的資料夾放這裡
        # output_xml=Path("results/output.xml"),  # 若有固定位置可指定
    )
    if result is None:
        sys.exit(1)


if __name__ == "__main__":
    main()