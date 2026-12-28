from hir_youtube_ai_manager.approval import is_private_upload_approved, upload_environment


def test_both_label_and_owner_comment_required():
    issue = {
        "labels": ["youtube-private-approved"],
        "comments": ["Approved for private upload by channel owner"],
    }
    assert is_private_upload_approved(issue)


def test_label_without_owner_comment_blocked():
    issue = {
        "labels": ["youtube-private-approved"],
        "comments": ["looks good"],
    }
    assert not is_private_upload_approved(issue)


def test_upload_environment_blocks():
    result = upload_environment({"labels": [], "comments": []})
    assert result["approved"] is False
    assert result["hir_approved_private_upload"] == "false"
    assert result["privacy"] == "blocked"
