import builtins
import importlib
import os
import sys
from unittest.mock import MagicMock, patch

# Ensure hw03 is importable
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

mod = importlib.import_module("main_client_api")


def test_list_buckets_uses_client_and_sets_selection(capsys):
    fake_client = MagicMock()
    fake_client.list_buckets.return_value = {"Buckets": [{"Name": "b1"}, {"Name": "b2"}]}

    with patch.object(mod, "s3_client", fake_client), patch.object(builtins, "input", lambda *_: "2"):
        mod.list_buckets()

    fake_client.list_buckets.assert_called_once()
    assert mod.SELECTED_BUCKET == "b2"
    assert "Buckets available:" in capsys.readouterr().out


def test_list_objects_in_bucket_calls_list_objects_v2(capsys):
    mod.SELECTED_BUCKET = "b1"
    fake_client = MagicMock()
    fake_client.list_objects_v2.return_value = {"Contents": [{"Key": "a.txt"}, {"Key": "dir/b.txt"}]}

    with patch.object(mod, "s3_client", fake_client), patch.object(builtins, "input", lambda *_: ""):
        mod.list_objects_in_bucket()

    # Accept either with or without Prefix, depending on your implementation
    called = any(
        kw.get("Bucket") == "b1" for (_a, _b, kw) in [fake_client.list_objects_v2.mock_calls[0]]
    )
    assert called
    out = capsys.readouterr().out
    assert "a.txt" in out and "dir/b.txt" in out


def test_upload_single_file_calls_upload_file(tmp_path):
    mod.SELECTED_BUCKET = "b1"
    fake_client = MagicMock()

    local = tmp_path / "x.txt"
    local.write_text("x")

    with patch.object(mod, "s3_client", fake_client), patch.object(builtins, "input", side_effect=[str(local), "x.txt"]):
        mod.upload_single_file()

    fake_client.upload_file.assert_called_once_with(str(local), "b1", "x.txt")


def test_delete_object_calls_client_delete():
    mod.SELECTED_BUCKET = "b1"
    fake_client = MagicMock()

    with patch.object(mod, "s3_client", fake_client), patch.object(builtins, "input", lambda *_: "z.txt"):
        mod.delete_object()

    fake_client.delete_object.assert_called_once_with(Bucket="b1", Key="z.txt")

