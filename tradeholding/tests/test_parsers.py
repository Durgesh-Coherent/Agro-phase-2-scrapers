"""Offline parser tests using saved HTML fixtures."""

from pathlib import Path

from src.parsers.products_parser import parse_company_products, parse_product_count
from src.parsers.profile_parser import parse_profile
from src.parsers.search_parser import parse_result_count, parse_search_results

FIXTURES = Path(__file__).resolve().parent / "fixtures"


def test_search_results_fixture():
    html = (FIXTURES / "search_amino_acid_sa.html").read_text(encoding="utf-8")
    assert parse_result_count(html) == 1
    hits = parse_search_results(html)
    assert len(hits) == 1
    assert hits[0]["company_id"] == "160777"
    assert hits[0]["company_name"] == "Tabuk Chemical Fertilizer Factory"
    assert "Saudi Arabia" in hits[0]["location"]


def test_profile_fixture():
    html = (FIXTURES / "profile_160777.html").read_text(encoding="utf-8")
    profile = parse_profile(
        html,
        "160777",
        "https://www.tradeholding.net/default.cgi/action/viewcompanies/companyid/160777/",
    )
    assert profile["company_name"] == "Tabuk Chemical Fertilizer Factory"
    assert profile["contact_person"] == "Hussam Jarrar"
    assert profile["job_title"] == "Marketing Manager"
    assert profile["main_country"] == "Saudi Arabia"
    assert profile["main_city"] == "Tabuk"
    assert "premium grade" in profile["description"].lower()
    assert "FertPlus NPK Powder" in profile["product_list"]
    assert "amino acids" in profile["selling_keywords"]
    assert profile["company_type"] == "Manufacturer"


def test_profile_alumart_fixture():
    html = (FIXTURES / "profile_145203.html").read_text(encoding="utf-8")
    profile = parse_profile(
        html,
        "145203",
        "https://www.tradeholding.net/default.cgi/action/viewcompanies/companyid/145203/",
    )
    assert profile["company_name"] == "Alumart for Trading"
    assert "Introduce Our Selves" in profile["description"]
    assert "Buying" not in profile["description"]
    assert profile["main_city"] == "Ar Riyad"
    assert profile["main_country"] == "Saudi Arabia"
    assert "Companies from Saudi Arabia" not in profile["main_city"]
    assert profile["company_type"] == "Trading Company"
    assert "aluminum" in profile["buying_keywords"]


def test_products_fixture():
    html = (FIXTURES / "products_160777.html").read_text(encoding="utf-8")
    assert parse_product_count(html) == 2
    products = parse_company_products(html)
    assert products == [
        "FertPlus NPK Powder",
        "Amino Cal 12 - Organic calcium",
    ]


if __name__ == "__main__":
    test_search_results_fixture()
    test_profile_fixture()
    test_profile_alumart_fixture()
    test_products_fixture()
    print("All parser tests passed.")
