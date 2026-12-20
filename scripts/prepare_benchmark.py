import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from phishlens.data.benchmark import prepare_benchmark, verify_hashes
from phishlens.data.reference import PARTITION_HASHES, SOURCE_HASHES


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Rebuild or verify the December benchmark."
    )
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--sources", type=Path, help="Directory containing original snapshots"
    )
    args = parser.parse_args()

    if args.sources is None:
        verify_hashes(args.output, PARTITION_HASHES)
        print("All nine partition hashes match.")
        return

    if args.output.exists():
        parser.error("Output directory already exists. Choose a new directory.")
    verify_hashes(args.sources, SOURCE_HASHES)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.output.parent) as temporary:
        staging = Path(temporary)
        output = staging / "benchmark"
        output.mkdir()
        prepare_benchmark(args.sources, output, staging / "pool.csv")
        verify_hashes(output, PARTITION_HASHES)
        output.rename(args.output)
    print("All nine partitions rebuilt and verified.")


if __name__ == "__main__":
    main()
