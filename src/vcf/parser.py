from pathlib import Path


def parse_vcf(file_path):
    variants = []

    file_path = Path(file_path)

    with file_path.open("r") as file:

        for line in file:

            line = line.strip()

            # Skip metadata/header lines
            if not line or line.startswith("##"):
                continue

            # Read column names
            if line.startswith("#CHROM"):
                columns = line.lstrip("#").split("\t")
                continue

            # Read variant
            fields = line.split("\t")

            variant = {
                "chromosome": fields[0],
                "position": int(fields[1]),
                "id": fields[2],
                "reference": fields[3],
                "alternate": fields[4],
                "quality": fields[5],
                "filter": fields[6],
                "info": fields[7]
            }

            variants.append(variant)

    return variants


if __name__ == "__main__":

    file_path = "data/sample/sample.vcf"

    variants = parse_vcf(file_path)

    for variant in variants:
        print(variant)