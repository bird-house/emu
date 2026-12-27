import pytest
import json
from pywps import Service
from pywps.tests import assert_response_success

from .common import client_for, resource_file
from emu.processes.wps_wordcounter import WordCounter


@pytest.mark.parametrize("as_file", [False, True], ids=["inline", "file"])
def test_wps_wordcount_unicode(tmp_path, as_file):
    text = "café, 東京 café! 你好 你好 你好"
    if as_file:
        path = tmp_path / "words.txt"
        path.write_bytes(text.encode("utf-8"))
        datainputs = f"text=@xlink:href={path.as_uri()}"
    else:
        datainputs = f"text={text}"

    client = client_for(Service(processes=[WordCounter()]))
    resp = client.get(
        service="wps",
        request="execute",
        version="1.0.0",
        identifier="wordcounter",
        datainputs=datainputs,
        rawdataoutput="output=@mimetype=application/json",
    )

    assert resp.status_code == 200
    assert json.loads(resp.data) == [[3, "你好"], [2, "café"], [1, "東京"]]


def test_wps_wordcount_file():
    client = client_for(Service(processes=[WordCounter()]))
    datainputs = "text=@xlink:href=file://{}".format(
        resource_file('alice-in-wonderland.txt'))
    resp = client.get(
        service='wps', request='execute', version='1.0.0',
        identifier='wordcounter',
        datainputs=datainputs)
    assert_response_success(resp)


@pytest.mark.online
def test_wps_wordcount_href():
    client = client_for(Service(processes=[WordCounter()]))
    datainputs = "text=@xlink:href={}".format(
        "https://en.wikipedia.org/wiki/Web_Processing_Service")
    resp = client.get(
        service='wps', request='execute', version='1.0.0',
        identifier='wordcounter',
        datainputs=datainputs,
        rawdataoutput='output=@mimetype=application/json'
    )

    assert resp.status_code == 200
    json.loads(resp.data)
