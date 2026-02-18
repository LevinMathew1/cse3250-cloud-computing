import builtins
import importlib
import os
import sys
from unittest.mock import MagicMock, patch

# Ensure hw03 is importable
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

mod = importlib.import_module("main_resource_api")


def test_get_file_uses_resource_object_get():
    fake_res = MagicMock()
    fake_obj = MagicMock()
    fake_obj.get.return_value = {"Body": MagicMock(read=lambda: b"abc")}
    fake_res.Object.return_value = fake_obj

    with patch.object(mod, "s3_resource", fake_res):
        data = mod.get_file("b1", "folder", "x.txt")

    fake_res.Object.assert_called_once_with("b1", "folder/x.txt")
    fake_obj.get.assert_called_once()
    assert data == b"abc"


def test_list_buckets_resource_collection_sets_selection(capsys):
    # buckets.all() → iterable of buckets with .name
    fake_bucket1 = MagicMock(); fake_bucket1.name = "b1"
    fake_bucket2 = MagicMock(); fake_bucket2.name = "b2"
    fake_res = MagicMock()
    fake_res.buckets.all.return_value = [fake_bucket1, fake_bucket2]

    with patch.object(mod, "s3_resource", fake_res), patch.object(builtins, "input", lambda *_: "1"):
        mod.list_buckets()

    fake_res.buckets.all.assert_called_once()
    assert mod.SELECTED_BUCKET == "b1"
    assert "Selected bucket: b1" in capsys.readouterr().out


def test_list_object_versions_resource_filter(capsys):
    mod.SELECTED_BUCKET = "b1"
    fake_ver = MagicMock()
    fake_ver.id = "vid"
    fake_ver.last_modified = "now"
    fake_ver.size = 12

    fake_bucket = MagicMock()
    fake_bucket.object_versions.filter.return_value = [fake_ver]

    fake_res = MagicMock()
    fake_res.Bucket.return_value = fake_bucket

    with patch.object(mod, "s3_resource", fake_res), patch.object(builtins, "input", lambda *_: "k.txt"):
        mod.list_object_versions()

    fake_res.Bucket.assert_called_once_with("b1")
    fake_bucket.object_versions.filter.assert_called_once_with(Prefix="k.txt")
    out = capsys.readouterr().out
    assert "VersionId: vid" in out
