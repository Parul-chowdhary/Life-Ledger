from lifeledger_services.search_engine import InvertedIndex


def test_reindexing_removes_old_term_and_phonetic_postings():
    index = InvertedIndex()
    index.add_document("doc-1", {"title": "Robert"})
    index.add_document("doc-2", {"title": "Rupert"})

    index.add_document("doc-1", {"title": "Apple"})

    assert {result["doc_id"] for result in index.search("Robert")} == {"doc-2"}
    assert {result["doc_id"] for result in index.search("Apple")} == {"doc-1"}

    index.remove_document("doc-2")

    assert index.search("Robert") == []
