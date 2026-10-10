from pathlib import Path
from urllib.request import urlopen
import gzip
import shutil
import ssl
ssl._create_default_https_context = ssl._create_unverified_context

BASE_URL = (
    "https://hgdownload.soe.ucsc.edu/"
    "goldenpath/hg38/chromosomes/"
)


CHROMOSOMES = [
    "chr5",
    "chr12",
    "chr19",
]


PROJECT_ROOT = (
    Path(__file__).resolve().parents[1]
)


REFERENCE_DIR = (
    PROJECT_ROOT
    / "data"
    / "reference"
    / "GRCh38"
)


def download_chromosome(
    chromosome: str,
) -> Path:

    gz_filename = (
        f"{chromosome}.fa.gz"
    )

    fasta_filename = (
        f"{chromosome}.fa"
    )

    url = (
        BASE_URL
        + gz_filename
    )

    gz_path = (
        REFERENCE_DIR
        / gz_filename
    )

    fasta_path = (
        REFERENCE_DIR
        / fasta_filename
    )

    print(
        f"Downloading {chromosome}..."
    )

    with urlopen(url) as response:

        with open(
            gz_path,
            "wb",
        ) as output:

            shutil.copyfileobj(
                response,
                output,
            )

    print(
        f"Downloaded: {gz_path}"
    )

    print(
        f"Decompressing {chromosome}..."
    )

    with gzip.open(
        gz_path,
        "rb",
    ) as compressed:

        with open(
            fasta_path,
            "wb",
        ) as output:

            shutil.copyfileobj(
                compressed,
                output,
            )

    print(
        f"Created: {fasta_path}"
    )

    # Remove compressed file after
    # successful decompression.

    gz_path.unlink()

    return fasta_path


def main():

    REFERENCE_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    print(
        "GRCh38 reference download"
    )

    print(
        f"Destination:\n"
        f"{REFERENCE_DIR}"
    )

    for chromosome in CHROMOSOMES:

        fasta_path = (
            REFERENCE_DIR
            / f"{chromosome}.fa"
        )

        if fasta_path.exists():

            print(
                f"{chromosome} already exists. "
                f"Skipping."
            )

            continue

        download_chromosome(
            chromosome
        )

    print()
    print(
        "GRCh38 reference setup complete."
    )


if __name__ == "__main__":
    main()