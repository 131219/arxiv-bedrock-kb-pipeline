from arxiv_pipeline.common.models import ArchiveWorkItem


def test_archive_work_item_accepts_batch_contract() -> None:
    item = ArchiveWorkItem.model_validate(
        {
            "runId": "poc-run-001",
            "sourceBucket": "arxiv",
            "sourceKey": "pdf/example.tar",
            "requestPayer": "requester",
            "destinationBucket": "research-corpus-example",
            "destinationPrefix": "knowledge-base/arxiv/papers/",
            "statusPrefix": "status/arxiv/",
        }
    )

    assert item.run_id == "poc-run-001"
    assert item.request_payer == "requester"
