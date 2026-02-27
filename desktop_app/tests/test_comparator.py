import pandas as pd

from comparator import BarcodeComparator, normalize_barcode


def test_normalize_barcode():
    assert normalize_barcode(" 0123-45 ") == "012345"
    assert normalize_barcode("12345.0") == "12345"
    assert normalize_barcode(None) is None


def test_compare_existing_and_missing():
    comparator = BarcodeComparator()
    ref = pd.DataFrame({"barcode": ["111", "222", "333"]})
    sap = pd.DataFrame({"sap_code": ["111", "999", "333", "000"]})

    result = comparator.compare(ref, sap, "barcode", "sap_code")

    assert len(result.existing_rows) == 2
    assert len(result.missing_rows) == 2


def test_detect_barcode_column_from_name():
    comparator = BarcodeComparator()
    df = pd.DataFrame(
        {
            "Description": ["a", "b"],
            "EAN Code": ["1234567890123", "4567890123456"],
        }
    )

    detection = comparator.detect_barcode_column(df, "sap")
    assert detection.column == "EAN Code"
    assert detection.confidence > 0.3
