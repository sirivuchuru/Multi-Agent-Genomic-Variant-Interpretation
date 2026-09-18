from src.vcf.annotator import create_annotation_record


def test_annotation_framework():

    variant = {
        "chromosome": "17",
        "position": 7674220,
        "id": "rs121913529",
        "reference": "C",
        "alternate": "T",
        "variant_type": "SNV",
        "info": "GENE=TP53"
    }

    annotation = create_annotation_record(variant)

    print("\nAnnotation Record:")
    print(annotation)

    assert annotation["variant"]["chromosome"] == "17"
    assert annotation["variant"]["position"] == 7674220
    assert annotation["gene"] == "TP53"

    assert annotation["clinical"]["clinvar"] is None
    assert annotation["population"]["gnomad"] is None