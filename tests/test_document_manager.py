"""Unit tests for the Streamlit-independent document manager."""

from __future__ import annotations

import pytest

from modules.document_manager import (
    MANUAL_SOURCE,
    DocumentParseError,
    add_documents,
    content_preview,
    dataset_summary,
    decode_text,
    derive_title,
    document_categories,
    document_sources,
    filter_documents,
    generate_document_id,
    parse_csv,
    parse_headlines,
    parse_txt,
    remove_document,
)


SAMPLE_TXT = """Cambodia announces new economic policies.

Artificial intelligence is changing education.


Manchester City wins a football match.
"""


class TestTxtParsing:
    def test_splits_blank_line_separated_paragraphs(self) -> None:
        documents = parse_txt(SAMPLE_TXT, "news.txt")

        assert len(documents) == 3
        assert [document["id"] for document in documents] == [
            "DOC-0001",
            "DOC-0002",
            "DOC-0003",
        ]
        assert documents[0]["content"] == "Cambodia announces new economic policies."
        assert documents[0]["title"] == "Cambodia announces new economic policies."
        assert documents[0]["source"] == "news.txt"
        assert documents[0]["category"] is None

    def test_ignores_empty_paragraphs_and_whitespace(self) -> None:
        documents = parse_txt("\n\n  First document.  \n\n \n\n\nSecond document.\n\n", "mixed.txt")

        assert [document["content"] for document in documents] == [
            "First document.",
            "Second document.",
        ]

    def test_title_uses_first_sentence_but_content_is_preserved(self) -> None:
        paragraph = "AI reshapes classrooms. Schools adapt quickly."
        documents = parse_txt(paragraph, "ai.txt")

        assert documents[0]["title"] == "AI reshapes classrooms."
        assert documents[0]["content"] == paragraph

    def test_empty_file_raises_parse_error(self) -> None:
        with pytest.raises(DocumentParseError):
            parse_txt("   \n\n  ", "empty.txt")


class TestEncoding:
    def test_utf8_bom_is_stripped(self) -> None:
        documents = parse_txt(b"\xef\xbb\xbfBOM headline text.", "bom.txt")

        assert documents[0]["content"] == "BOM headline text."
        assert documents[0]["title"] == "BOM headline text."

    def test_invalid_utf8_falls_back_to_legacy_encoding(self) -> None:
        payload = "Caf\xe9 opens downtown".encode("cp1252")

        assert decode_text(payload) == "Café opens downtown"

    def test_derive_title_shortens_long_text(self) -> None:
        title = derive_title("word " * 60)

        assert len(title) <= 91
        assert title.endswith("…")


class TestCsvParsing:
    def test_title_content_and_optional_category(self) -> None:
        csv = (
            "id,title,content,category\n"
            "1,New economic policy,Cambodia announces new policies,Economy\n"
            "2,AI transforms education,Artificial intelligence changes schools,Technology\n"
        )

        documents = parse_csv(csv, "articles.csv")

        assert len(documents) == 2
        assert documents[0]["title"] == "New economic policy"
        assert documents[0]["content"] == "Cambodia announces new policies"
        assert documents[0]["category"] == "Economy"
        assert documents[1]["id"] == "DOC-0002"

    def test_csv_without_id_or_category(self) -> None:
        csv = "title,content\nPolicy update,Cambodia announces new policies\n"

        documents = parse_csv(csv, "simple.csv")

        assert documents[0]["id"] == "DOC-0001"
        assert documents[0]["category"] is None
        assert documents[0]["source"] == "simple.csv"

    def test_headline_only_column_becomes_title_and_content(self) -> None:
        csv = "headline\nNew economic policy\nAI transforms education\n"

        documents = parse_csv(csv, "headlines.csv")

        assert [document["title"] for document in documents] == [
            "New economic policy",
            "AI transforms education",
        ]
        assert [document["content"] for document in documents] == [
            "New economic policy",
            "AI transforms education",
        ]

    def test_content_only_column_derives_title(self) -> None:
        csv = "content\nCambodia announces new policies. More details follow.\n"

        documents = parse_csv(csv, "content.csv")

        assert documents[0]["title"] == "Cambodia announces new policies."
        assert documents[0]["content"].startswith("Cambodia announces new policies. More")

    def test_csv_without_text_columns_raises_helpful_error(self) -> None:
        with pytest.raises(DocumentParseError, match="no usable text columns"):
            parse_csv("id,category\n1,Economy\n", "metadata.csv")

    def test_csv_with_empty_rows_is_rejected(self) -> None:
        with pytest.raises(DocumentParseError):
            parse_csv("title,content\n,\n", "blank.csv")

    def test_category_is_never_part_of_content(self) -> None:
        documents = parse_csv(
            "title,content,category\nPolicy,Cambodia announces new policies,Economy\n",
            "category.csv",
        )

        assert "Economy" not in documents[0]["content"]


class TestIdentifiers:
    def test_ids_continue_after_existing_documents(self) -> None:
        existing = [{"id": "DOC-0007"}, {"id": "DOC-0002"}]

        assert generate_document_id(existing) == "DOC-0008"

    def test_ids_are_unique_across_multiple_files(self) -> None:
        documents = parse_txt("First article.", "one.txt")
        documents += parse_txt("Second article.", "two.txt", existing=documents)
        documents += parse_txt("Third article.", "three.txt", existing=documents)

        ids = [document["id"] for document in documents]
        assert ids == ["DOC-0001", "DOC-0002", "DOC-0003"]
        assert len(ids) == len(set(ids))


class TestManualInput:
    def test_each_non_empty_line_is_a_document(self) -> None:
        documents = parse_headlines("  Headline one  \n\nHeadline two\n   \n")

        assert [document["content"] for document in documents] == [
            "Headline one",
            "Headline two",
        ]
        assert documents[0]["source"] == MANUAL_SOURCE
        assert documents[0]["title"] == "Headline one"


class TestSearchAndFilters:
    @pytest.fixture()
    def documents(self) -> list[dict[str, object]]:
        return [
            {
                "id": "DOC-0001",
                "title": "Economic outlook",
                "content": "Cambodia announces new policies.",
                "source": "economy.txt",
                "category": "Economy",
            },
            {
                "id": "DOC-0002",
                "title": "Classroom AI",
                "content": "Artificial intelligence changes education.",
                "source": "tech.csv",
                "category": "Technology",
            },
            {
                "id": "DOC-0003",
                "title": "Match report",
                "content": "Manchester City wins a football match.",
                "source": "sport.txt",
                "category": None,
            },
        ]

    def test_search_by_title(self, documents: list[dict[str, object]]) -> None:
        results = filter_documents(documents, query="economic")

        assert [document["id"] for document in results] == ["DOC-0001"]

    def test_search_by_content_is_case_insensitive(self, documents: list[dict[str, object]]) -> None:
        results = filter_documents(documents, query="ARTIFICIAL")

        assert [document["id"] for document in results] == ["DOC-0002"]

    def test_filter_by_source_and_category(self, documents: list[dict[str, object]]) -> None:
        assert [d["id"] for d in filter_documents(documents, source="sport.txt")] == ["DOC-0003"]
        assert [d["id"] for d in filter_documents(documents, category="Technology")] == ["DOC-0002"]

    def test_metadata_helpers(self, documents: list[dict[str, object]]) -> None:
        assert document_sources(documents) == ["economy.txt", "sport.txt", "tech.csv"]
        assert document_categories(documents) == ["Economy", "Technology"]
        assert dataset_summary(documents) == {"documents": 3, "files": 3, "categorized": 2}


class TestCollectionOperations:
    def test_remove_only_target_document(self) -> None:
        documents = parse_txt("One.\n\nTwo.\n\nThree.", "three.txt")

        remaining = remove_document(documents, "DOC-0002")

        assert [document["id"] for document in remaining] == ["DOC-0001", "DOC-0003"]
        assert len(documents) == 3  # original collection is untouched

    def test_add_documents_preserves_existing(self) -> None:
        existing = parse_txt("Existing.", "a.txt")
        added = parse_txt("New.", "b.txt", existing=existing)

        combined = add_documents(existing, added)

        assert [document["id"] for document in combined] == ["DOC-0001", "DOC-0002"]

    def test_content_preview_shortens_with_ellipsis(self) -> None:
        preview = content_preview("word " * 100, limit=40)

        assert len(preview) <= 41
        assert preview.endswith("…")
